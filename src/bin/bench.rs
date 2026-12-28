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
//   `RESET <cause>, <trace>`                why the bench starts, as the chip says,
//                                           and what the last run left in the memory:
//                                           its last record, the place of a panic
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
//   `HEAD <n> …`, `LINE room|burst|lost us=<t>`, `BURST end sent=<n>`, `LONG …`,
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

/// What the last run left behind (Story 11.5 review): the startup code does not
/// clear `.uninit`, and the memory outlives a reset, but not a loss of power.
#[repr(C)]
#[derive(Clone, Copy)]
struct Trace {
    /// [`Trace::WRITTEN`] once a run has begun.
    written: u32,
    /// The last record that was started.
    record: u32,
    /// The place of a panic: the line, and the end of the file's name. After a
    /// hard fault, the address of the instruction.
    line: u32,
    file: [u8; 40],
}

#[unsafe(link_section = ".uninit.TRACE")]
static mut TRACE: MaybeUninit<Trace> = MaybeUninit::uninit();

impl Trace {
    const WRITTEN: u32 = 0x7ACE_0115;

    /// Record `record` begins. Out of line, like the report: the bench task's
    /// frame lies under every measured call.
    #[inline(never)]
    fn start(record: u32) {
        let new = Trace {
            written: Self::WRITTEN,
            record,
            line: 0,
            file: [0; 40],
        };
        new.write();
    }

    fn read() -> Trace {
        // SAFETY: every bit pattern is a `Trace`; volatile, since the last run
        // wrote it.
        unsafe { core::ptr::addr_of!(TRACE).cast::<Trace>().read_volatile() }
    }

    fn write(self) {
        // SAFETY: Core 0 alone writes while it runs; a panic or a fault, on
        // either core, writes last and resets the chip.
        unsafe {
            core::ptr::addr_of_mut!(TRACE)
                .cast::<Trace>()
                .write_volatile(self);
        }
    }

    /// Keeps the place and resets the chip.
    fn end(file: &str, line: u32) -> ! {
        let mut trace = Self::read();
        let name = file.as_bytes();
        let name = &name[name.len().saturating_sub(trace.file.len())..];
        for (to, from) in trace.file.iter_mut().zip(name) {
            *to = *from;
        }
        trace.line = line;
        trace.write();
        rp2040_hal::reset()
    }
}

/// What caused the last reset, from the chip's own registers.
fn last_reset() -> &'static str {
    let reason = embassy_rp::pac::WATCHDOG.reason().read();
    let chip = embassy_rp::pac::VREG_AND_CHIP_RESET.chip_reset().read();
    if reason.force() {
        "by the firmware"
    } else if reason.timer() {
        "by the watchdog"
    } else if chip.had_run() {
        "by the RUN pin"
    } else if chip.had_psm_restart() {
        "by a debugger"
    } else if chip.had_por() {
        "by a loss of power"
    } else {
        "unknown"
    }
}

/// The `RESET` line.
#[inline(never)]
fn say_why_it_starts() {
    let last = Trace::read();
    let why = last_reset();
    if last.written != Trace::WRITTEN {
        log::info!("RESET {}, no trace", why);
    } else if last.file[0] == 0 {
        log::info!("RESET {}, no panic, record {}", why, last.record);
    } else {
        let end = last.file.iter().position(|byte| *byte == 0);
        let file = &last.file[..end.unwrap_or(last.file.len())];
        let file = core::str::from_utf8(file).unwrap_or("?");
        log::info!(
            "RESET {}, panic at {}:{}, record {}",
            why,
            file,
            last.line,
            last.record
        );
    }
}

#[panic_handler]
fn panic(info: &PanicInfo) -> ! {
    match info.location() {
        Some(at) => Trace::end(at.file(), at.line()),
        None => Trace::end("panic", 0),
    }
}

#[cortex_m_rt::exception]
unsafe fn HardFault(frame: &cortex_m_rt::ExceptionFrame) -> ! {
    Trace::end("hard fault", frame.pc())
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
    say_why_it_starts();
    Timer::after_millis(LINE_PACE_MS).await;
    Trace::start(0);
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
                    Trace::start(idx);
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

/// A block's name in a log record, as the blockchain writes it: every byte of
/// the hash is a `write!` of its own, which takes most of the line's time.
struct Name(u32, [u8; 32]);

impl core::fmt::Display for Name {
    fn fmt(&self, f: &mut core::fmt::Formatter<'_>) -> core::fmt::Result {
        write!(f, "{}:", self.0)?;
        self.1.iter().try_for_each(|byte| write!(f, "{byte:02x}"))
    }
}

/// One line with the fields of the blockchain's `head` record; the time it
/// took.
#[inline(never)]
fn time_head_line(no: u32) -> u64 {
    let name = Name(no + 100_000, core::hint::black_box([0xA5; 32]));
    let t0 = Instant::now();
    log::info!(
        "HEAD {} head block={} creator={} kind={} txs={} votes={} spent={} added={} value={} tail={}",
        no,
        name,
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
    // Without a pause. A head line takes about as long as the console needs to
    // send one, so the queue of ten lines fills slowly.
    let mut times = [0u64; BURST as usize];
    for (no, us) in (100..).zip(&mut times) {
        *us = time_head_line(no);
    }
    // Until eight are lost, which takes about 10 µs each, a fraction of any
    // that gets into the queue. The last one is lost: the next line that gets
    // through, a warning, then has a notice before it. The bound only keeps a
    // wrong guess from running for ever.
    let mut lost = [0u64; 8];
    let mut found = 0;
    let mut sent = BURST;
    while sent < 20 * BURST && found < lost.len() {
        sent += 1;
        let us = time_head_line(99 + sent);
        if us < 40 {
            lost[found] = us;
            found += 1;
        }
    }
    Timer::after_millis(500).await;
    log::warn!("BURST end sent={}", sent);
    Timer::after_millis(500).await;
    for us in times {
        line(format_args!("LINE burst us={}", us)).await;
    }
    for us in &lost[..found] {
        line(format_args!("LINE lost us={}", us)).await;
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
