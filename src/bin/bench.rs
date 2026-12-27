// Story 12.3 — the RP2040 per-block timing bench (DEC-414..418).
//
// Replays the generator's `inputs.bin` (moonblokz-blockchain, `bench_inputs`
// test) through the blockchain's public calls on the production profile,
// timing each call with the 1 µs embassy timer, and logs one line per record
// for `tools/bench/bench.py`. Core 0 runs the bench (it owns the flash), Core 1
// the USB console, as in the node firmware.
//
// Build: `MOONBLOKZ_BENCH_INPUTS=<dir>/<scheme>` and
// `MOONBLOKZ_NODE_ZERO_PUBLIC_KEY=<dir>/<scheme>/node-zero.pk`, then
// `cargo build --release --no-default-features --features <scheme>,bench --bin bench`.
//
// Record format (story 12.3 Dev Notes, "Bench input format"): `kind u8,
// expect u8, len u16 LE, payload`. Story 12.5 adds TICK (`on_tick`), CLOCK
// (the session clock: the first CLOCK of a session fixes the anchor at its own
// `virtual_now`, every later record runs at anchor + the latest offset) and
// IDENTITY between sessions (the next ERASE takes it). Output lines (each
// under the console's 384 B):
//   `BENCH start records=<n>`
//   `SEED <i> us=<t>`                       node-seed derivation repetitions
//   `SIGN <i> us=<t>`                       one signature by the first identity
//   `M <idx> <label>`                       a phase mark
//   `I <idx> node=<id>`                     a later identity
//   `C <idx> <offset>`                      a session clock offset (ms)
//   `R <idx> <kind> <expect> <got> us=<t>[ next=<d>|idle] d=<hex>`  one timed
//                                           call; `next` in a clock session, the
//                                           returned instant − the anchor; `d`
//                                           the digest of the complete answer
//   `DIGEST <hex>`                          one digest over all of them
//   `FAIL <idx> <what>`                     the run stops here
//   `STACK core0 <bytes>`                   painted high-water mark
//   `HEAD <n> …`, `LINE room|burst us=<t>`, `BURST end sent=<n>`, `LONG …`,
//   `AFTER long`                            the console's own checks (11.5)
//   `BENCH done`, then `LEVEL <level>` lines for the script's commands

#![no_std]
#![no_main]

#[path = "../profile.rs"]
mod profile;
#[path = "../replay.rs"]
mod replay;
#[path = "../stack_paint.rs"]
mod stack_paint;

use core::mem::MaybeUninit;
use core::panic::PanicInfo;

use embassy_executor::{Executor, Spawner};
use embassy_rp::Peri;
use embassy_rp::clocks::RoscRng;
use embassy_rp::multicore::Stack;
use embassy_rp::peripherals::FLASH;
use embassy_time::{Instant, Timer};
use moonblokz_blockchain::StoredBlock;
use moonblokz_crypto::{Crypto, CryptoTrait, PUBLIC_KEY_SIZE};
use moonblokz_storage::{INIT_PARAMS_SIZE, StorageTrait};
use profile::*;
use replay::*;
use static_cell::StaticCell;

/// The generator's records for this scheme.
static INPUTS: &[u8] = include_bytes!(concat!(env!("MOONBLOKZ_BENCH_INPUTS"), "/inputs.bin"));
/// The fixtures' node #0 public key: the chain's trust anchor (FR69).
const NODE_ZERO_PUBLIC_KEY: [u8; PUBLIC_KEY_SIZE] =
    *include_bytes!(env!("MOONBLOKZ_NODE_ZERO_PUBLIC_KEY"));

/// Node-seed derivation repetitions.
const SEED_REPS: u32 = 8;
/// Story 12.5: `CryptoTrait::sign` repetitions and the message they sign.
const SIGN_REPS: u32 = 8;
const SIGN_MESSAGE: [u8; 32] = [0xA5; 32];
/// After each line: the console's log channel holds 10 lines and drops on full.
const LINE_PACE_MS: u64 = 30;

const CORE1_STACK_SIZE: usize = 8 * 1024;
static mut CORE1_STACK: Stack<CORE1_STACK_SIZE> = Stack::new();
static EXECUTOR_CORE1: StaticCell<Executor> = StaticCell::new();

fn storage_flash_offset() -> usize {
    unsafe extern "C" {
        // Defined in the linker script.
        unsafe static __storage_flash_offset: u32;
    }
    core::ptr::addr_of!(__storage_flash_offset) as usize
}

#[panic_handler]
fn panic(_info: &PanicInfo) -> ! {
    rp2040_hal::reset()
}

/// The clock the replay times its calls with.
fn micros() -> u64 {
    Instant::now().as_micros()
}

async fn line(args: core::fmt::Arguments<'_>) {
    log::info!("{}", args);
    Timer::after_millis(LINE_PACE_MS).await;
}

/// Logs a failure and stops the bench (the host script reports the last line).
async fn fail(idx: u32, what: &str) -> ! {
    line(format_args!("FAIL {} {}", idx, what)).await;
    loop {
        Timer::after_secs(60).await;
    }
}

#[embassy_executor::task]
async fn bench_task(flash: Peri<'static, FLASH>) {
    let Ok(mut storage) = NodeStorage::new(flash, storage_flash_offset()) else {
        fail(0, "storage region is not page-aligned").await;
    };
    let records = {
        let mut count = 0u32;
        let mut offset = 0;
        while let Some((_, next)) = record_at(INPUTS, offset) {
            count += 1;
            offset = next;
        }
        // A record whose length runs past the end would otherwise end the
        // replay early and still print `BENCH done`.
        if offset != INPUTS.len() {
            fail(count, "inputs.bin is truncated after this record").await;
        }
        count
    };
    line(format_args!("BENCH start records={}", records)).await;

    let first = record_at(INPUTS, 0).and_then(|(r, next)| Some((identity_of(&r)?, next)));
    let Some(((mut own_node_id, mut key), mut offset)) = first else {
        fail(0, "first record is not IDENTITY").await;
    };
    let mut whole = Digest::new();
    let mut idx = 1u32;

    // The boot-time node-seed derivation (DEC-377 (S3)): 32 ring-oscillator
    // bytes and one SHA-256, as `load_identity` does.
    for i in 0..SEED_REPS {
        let mut entropy = [0u8; 32];
        let t0 = Instant::now();
        RoscRng.fill_bytes(&mut entropy);
        let seed = moonblokz_node_runtime::node_seed(&key, &entropy);
        let us = t0.elapsed().as_micros();
        core::hint::black_box(seed);
        line(format_args!("SEED {} us={}", i, us)).await;
    }

    // Story 12.5: one signature by the first identity's key, as the creation
    // path's `build_signed_into` makes it (DEC-249 timed signing alone; this
    // times it in the chain's build profile). Scoped, so `signer` does not
    // stay in the task future beside the sessions.
    {
        let Ok(signer) = Crypto::new(key) else {
            fail(0, "identity key invalid for this scheme").await;
        };
        for i in 0..SIGN_REPS {
            let t0 = Instant::now();
            let signature = signer.sign(&SIGN_MESSAGE);
            let us = t0.elapsed().as_micros();
            core::hint::black_box(signature);
            line(format_args!("SIGN {} us={}", i, us)).await;
        }
    }

    line(format_args!("PAINT start")).await;
    stack_paint::paint_core0();
    line(format_args!("PAINT done")).await;
    // One iteration per `Blockchain` lifetime ("session"), opened by an ERASE
    // or RESTART record: construct in place over the storage, run
    // `initialize_from_storage` (timed, logged under the opening record), then
    // replay records until the next ERASE / RESTART.
    //
    // The slot is a local of this task's own future across the awaits below,
    // so it lives in the task's static `TaskStorage`, as in the node runtime
    // (DEC-290) — never in a nested future, which the compiler may build on
    // the stack and copy (a 190 KB poll frame under bls-min-sig). A fresh slot
    // per iteration ends the session's borrow of `storage` with the
    // iteration, so the next ERASE can write it.
    'sessions: loop {
        let Some((opening, after_opening)) = record_at(INPUTS, offset) else {
            break;
        };
        // The generator labels each session with a MARK before its opening
        // record.
        if opening.kind == KIND_MARK {
            let label = core::str::from_utf8(opening.payload).unwrap_or("?");
            line(format_args!("M {} {}", idx, label)).await;
            offset = after_opening;
            idx += 1;
            continue;
        }
        // Story 12.5: a later identity for the following sessions.
        if opening.kind == KIND_IDENTITY {
            let Some(identity) = identity_of(&opening) else {
                fail(idx, "IDENTITY payload size").await;
            };
            (own_node_id, key) = identity;
            line(format_args!("I {} node={}", idx, own_node_id)).await;
            offset = after_opening;
            idx += 1;
            continue;
        }
        if opening.kind == KIND_ERASE {
            // Not timed: a full erase of the storage region (seconds).
            if storage
                .init(key, own_node_id, [0u8; INIT_PARAMS_SIZE])
                .is_err()
            {
                fail(idx, "storage init failed").await;
            }
        } else if opening.kind != KIND_RESTART {
            fail(idx, "a session must open with ERASE or RESTART").await;
        }
        let mut slot: MaybeUninit<Chain<'_>> = MaybeUninit::uninit();
        let Ok(crypto) = Crypto::new(key) else {
            fail(idx, "identity key invalid for this scheme").await;
        };
        let bc = node(
            &mut slot,
            &mut storage,
            crypto,
            own_node_id,
            NODE_ZERO_PUBLIC_KEY,
        );
        // Load-bearing: keeps `slot` a field of this future (DEC-290).
        embassy_futures::yield_now().await;

        let mut clock = Clock::OFF;
        let mut given: Option<StoredBlock> = None;
        let mut opened = false;
        while let Some((record, next)) = record_at(INPUTS, offset) {
            match record.kind {
                KIND_IDENTITY => continue 'sessions,
                KIND_ERASE | KIND_RESTART if opened => continue 'sessions,
                KIND_MARK => {
                    let label = core::str::from_utf8(record.payload).unwrap_or("?");
                    line(format_args!("M {} {}", idx, label)).await;
                }
                KIND_CLOCK => {
                    if clock.set(idx, &record).is_none() {
                        fail(idx, "CLOCK payload size").await;
                    }
                    line(format_args!("C {} {}", idx, clock.offset)).await;
                }
                kind => {
                    let answer = match call(bc, &record, clock.now(idx), &mut given) {
                        Ok(answer) => answer,
                        Err(what) => fail(idx, what).await,
                    };
                    whole.add(answer.digest);
                    line(format_args!(
                        "R {} {} {} {} {}",
                        idx,
                        kind,
                        record.expect,
                        answer.code,
                        answer.line(&clock)
                    ))
                    .await;
                    if record.expect != 0 && record.expect != answer.code {
                        fail(idx, "unexpected outcome").await;
                    }
                }
            }
            opened = true;
            offset = next;
            idx += 1;
        }
        break;
    }
    line(format_args!("DIGEST {:08x}", whole.short())).await;
    line(format_args!(
        "STACK core0 {}",
        stack_paint::used(stack_paint::core0_range())
    ))
    .await;
    console_lines().await;
    line(format_args!("BENCH done")).await;
    // For the script's commands: one line of each level, for ever.
    loop {
        log::trace!("LEVEL trace");
        log::debug!("LEVEL debug");
        log::info!("LEVEL info");
        log::warn!("LEVEL warn");
        log::error!("LEVEL error");
        Timer::after_millis(200).await;
    }
}

/// One line with the fields of the blockchain's `head` record; the time it
/// took.
#[inline(never)]
fn time_head_line(no: u32) -> u64 {
    let hash = core::hint::black_box([0xA5u8; 32]);
    let hash = hash.map(u64::from);
    let words: [u64; 4] = core::array::from_fn(|k| {
        hash[8 * k..8 * k + 8]
            .iter()
            .fold(0, |word, byte| word << 8 | byte)
    });
    let t0 = Instant::now();
    log::info!(
        "HEAD {} head block={}:{:016x}{:016x}{:016x}{:016x} creator={} kind={} txs={} votes={} spent={} added={} value={} tail={}",
        no,
        no + 100_000,
        words[0],
        words[1],
        words[2],
        words[3],
        no,
        1,
        13,
        12_345,
        0,
        0,
        987_654_321u64,
        no + 99_497
    );
    t0.elapsed().as_micros()
}

/// Story 11.5, left over from 11.1: the time of a head line with room in the
/// console's queue and with a full one, a burst that loses lines, and a line
/// that is too long. The host script counts what arrives.
async fn console_lines() {
    const BURST: u32 = 60;
    Timer::after_millis(500).await;
    for no in 0..8 {
        let us = time_head_line(no);
        line(format_args!("LINE room us={}", us)).await;
    }
    Timer::after_millis(500).await;
    // Without a pause: the queue of ten lines is full most of the time.
    let mut times = [0u64; BURST as usize];
    for (no, us) in (100..).zip(&mut times) {
        *us = time_head_line(no);
    }
    // Until one is lost, which takes about 10 µs instead of 90: the next line
    // that gets through, a warning, then has a notice before it.
    let mut sent = BURST;
    loop {
        sent += 1;
        if time_head_line(99 + sent) < 40 {
            break;
        }
    }
    Timer::after_millis(500).await;
    log::warn!("BURST end sent={}", sent);
    Timer::after_millis(500).await;
    for us in times {
        line(format_args!("LINE burst us={}", us)).await;
    }
    let long = [b'x'; 400];
    let long = core::str::from_utf8(&long).unwrap_or("");
    line(format_args!("LONG {}", long)).await;
    line(format_args!("AFTER long")).await;
}

#[embassy_executor::main]
async fn main(spawner: Spawner) {
    // The painted Core 0 high-water mark relies on the guard turning an
    // overflow into a fault; its absence is reported once the console runs.
    let stack_guard = embassy_rp::install_core0_stack_guard();
    let peripherals = embassy_rp::init(Default::default());
    let usb = peripherals.USB;
    embassy_rp::multicore::spawn_core1(
        peripherals.CORE1,
        unsafe { &mut *core::ptr::addr_of_mut!(CORE1_STACK) },
        move || {
            let executor1 = EXECUTOR_CORE1.init(Executor::new());
            executor1.run(|spawner| {
                rp_usb_console::start(spawner, log::LevelFilter::Info, usb, None);
            });
        },
    );
    // Let the host script's terminal connect.
    Timer::after_secs(5).await;
    if stack_guard.is_err() {
        line(format_args!("WARN core0 stack guard not installed")).await;
    }
    spawner.spawn(bench_task(peripherals.FLASH)).unwrap();
}
