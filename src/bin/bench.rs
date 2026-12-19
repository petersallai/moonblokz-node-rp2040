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
// under the console's 255 B):
//   `BENCH start records=<n>`
//   `SEED <i> us=<t>`                       node-seed derivation repetitions
//   `SIGN <i> us=<t>`                       one signature by the first identity
//   `M <idx> <label>`                       a phase mark
//   `I <idx> node=<id>`                     a later identity
//   `C <idx> <offset>`                      a session clock offset (ms)
//   `R <idx> <kind> <expect> <got> us=<t>[ next=<d>|idle]`  one timed call;
//                                           `next` in a clock session, the
//                                           returned instant − the anchor
//   `FAIL <idx> <what>`                     the run stops here
//   `STACK core0 <bytes>`                   painted high-water mark
//   `BENCH done`

#![no_std]
#![no_main]

#[path = "../profile.rs"]
mod profile;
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
use moonblokz_blockchain::{
    Blockchain, InitOutcome, NextCall, ReceiveBlockOutcome, ReceiveSupportOutcome,
    ReceiveTransactionOutcome, RejectReason, SupportView, TickOutcome,
};
use moonblokz_chain_types::{BlockView, TransactionView};
use moonblokz_configuration::{ChainConfiguration, NoopConfigChangeSink};
use moonblokz_crypto::{Crypto, CryptoTrait, PRIVATE_KEY_SIZE, PUBLIC_KEY_SIZE};
use moonblokz_storage::{INIT_PARAMS_SIZE, StorageTrait};
use profile::*;
use static_cell::StaticCell;

/// The generator's records for this scheme.
static INPUTS: &[u8] = include_bytes!(concat!(env!("MOONBLOKZ_BENCH_INPUTS"), "/inputs.bin"));
/// The fixtures' node #0 public key: the chain's trust anchor (FR69).
const NODE_ZERO_PUBLIC_KEY: [u8; PUBLIC_KEY_SIZE] =
    *include_bytes!(env!("MOONBLOKZ_NODE_ZERO_PUBLIC_KEY"));

/// A fixed construction seed: the bench replays, it does not need freshness
/// (DEC-377 (S3) is the production seed; its cost is timed separately).
const BENCH_SEED: [u8; 32] = [0x5A; 32];
/// Node-seed derivation repetitions.
const SEED_REPS: u32 = 8;
/// Story 12.5: `CryptoTrait::sign` repetitions and the message they sign.
const SIGN_REPS: u32 = 8;
const SIGN_MESSAGE: [u8; 32] = [0xA5; 32];
/// After each line: the console's log channel holds 10 lines and drops on full.
const LINE_PACE_MS: u64 = 30;

const KIND_IDENTITY: u8 = 0x01;
const KIND_MARK: u8 = 0x02;
const KIND_BLOCK: u8 = 0x10;
const KIND_TX: u8 = 0x11;
const KIND_SUPPORT: u8 = 0x12;
const KIND_TICK: u8 = 0x13;
const KIND_RESTART: u8 = 0x20;
const KIND_ERASE: u8 = 0x21;
const KIND_CLOCK: u8 = 0x22;

type Chain<'s> = Blockchain<
    Crypto,
    &'s mut NodeStorage,
    ChainConfiguration<NoopConfigChangeSink>,
    MAX_NODES,
    SNAKE_CHAIN_LENGTH_MAX,
    MAX_BLOCKS,
    MAX_BRANCH_COUNT,
    AVAILABLE_UTXO_BYTES,
    MEMPOOL_COMPACT_BYTES,
    MEMPOOL_MAX_ENTRIES,
>;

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

/// One record of `inputs.bin`.
struct Record {
    kind: u8,
    expect: u8,
    payload: &'static [u8],
}

/// The record at `offset` and the offset after it.
fn record_at(offset: usize) -> Option<(Record, usize)> {
    let header = INPUTS.get(offset..offset + 4)?;
    let len = u16::from_le_bytes([header[2], header[3]]) as usize;
    let payload = INPUTS.get(offset + 4..offset + 4 + len)?;
    Some((
        Record {
            kind: header[0],
            expect: header[1],
            payload,
        },
        offset + 4 + len,
    ))
}

/// An IDENTITY record's node id and private key (its size is checked by the caller).
fn identity_of(record: &Record) -> (u32, [u8; PRIVATE_KEY_SIZE]) {
    let mut id = [0u8; 4];
    id.copy_from_slice(&record.payload[..4]);
    let mut key = [0u8; PRIVATE_KEY_SIZE];
    key.copy_from_slice(&record.payload[4..4 + PRIVATE_KEY_SIZE]);
    (u32::from_le_bytes(id), key)
}

/// The clock the bench hands the chain for record `idx` outside a CLOCK
/// session (Story 8.4): one step of 2^32 ms per record, past any FR9 wait
/// (ID 1 is a `u32` of ms), so no block is paced — the generator's expected
/// outcomes are unpaced, and the bench times the per-block step, not the
/// wait. Inside a CLOCK session (Story 12.5) `Clock::now` applies instead.
fn virtual_now(idx: u32) -> u64 {
    (u64::from(idx) + 1) << 32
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

fn block_code(outcome: &ReceiveBlockOutcome) -> u8 {
    match outcome {
        ReceiveBlockOutcome::DuplicateKnown => 1,
        ReceiveBlockOutcome::AcceptedSilently => 2,
        ReceiveBlockOutcome::AcceptedAndSendSupport(_) => 3,
        ReceiveBlockOutcome::AcceptedAndSendReDisseminatedTx(_) => 4,
        ReceiveBlockOutcome::Rejected(RejectReason::OutOfWindow) => 5,
        ReceiveBlockOutcome::Rejected(RejectReason::InvalidEvidence) => 6,
        ReceiveBlockOutcome::Rejected(RejectReason::Unstorable) => 7,
        ReceiveBlockOutcome::Deferred { .. } => 8,
    }
}

fn transaction_code(outcome: &ReceiveTransactionOutcome) -> u8 {
    match outcome {
        ReceiveTransactionOutcome::NotReady => 1,
        ReceiveTransactionOutcome::AcceptedToMempool => 2,
        ReceiveTransactionOutcome::AlreadyConfirmed => 3,
        ReceiveTransactionOutcome::DuplicateInMempool => 4,
        ReceiveTransactionOutcome::Deferred => 5,
        ReceiveTransactionOutcome::Rejected => 6,
    }
}

fn support_code(outcome: &ReceiveSupportOutcome) -> u8 {
    match outcome {
        ReceiveSupportOutcome::Accepted => 1,
        ReceiveSupportOutcome::Rejected => 2,
    }
}

fn tick_code(outcome: &TickOutcome) -> u8 {
    match outcome {
        TickOutcome::Idle => 1,
        TickOutcome::RelayReleasedBlock(_) => 2,
        TickOutcome::SendCreatedBlock(_) => 3,
        TickOutcome::SendSupport(_) => 4,
        TickOutcome::SendParentRecoveryRequest(_) => 5,
        TickOutcome::SendMempoolReplenishmentRequest => 6,
    }
}

fn init_code(outcome: &InitOutcome) -> u8 {
    match outcome {
        InitOutcome::StartedCollecting => 1,
        InitOutcome::ResumedReady => 2,
        InitOutcome::ResumedCollecting => 3,
        InitOutcome::Rejected(_) => 4,
    }
}

// One timed call each, out of line: their frames are the roots
// `footprint.py --bench-inputs` measures, so each entry point's node peak is
// its own (AC7), and the outcome is reduced to its code before returning.

#[inline(never)]
fn time_restart(bc: &mut Chain<'_>, now: u64) -> (u8, u64) {
    let t0 = Instant::now();
    let (outcome, _) = bc.initialize_from_storage(now);
    (init_code(&outcome), t0.elapsed().as_micros())
}

#[inline(never)]
fn time_block(bc: &mut Chain<'_>, view: BlockView<'_>, now: u64) -> (u8, u64, NextCall) {
    let t0 = Instant::now();
    let (outcome, next) = bc.receive_block(view, now);
    (block_code(&outcome), t0.elapsed().as_micros(), next)
}

#[inline(never)]
fn time_transaction(
    bc: &mut Chain<'_>,
    view: TransactionView<'_>,
    now: u64,
) -> (u8, u64, NextCall) {
    let t0 = Instant::now();
    let (outcome, next) = bc.receive_transaction(view, now);
    (transaction_code(&outcome), t0.elapsed().as_micros(), next)
}

#[inline(never)]
fn time_support(bc: &mut Chain<'_>, view: SupportView<'_>, now: u64) -> (u8, u64, NextCall) {
    let t0 = Instant::now();
    let (outcome, next) = bc.receive_support(view, now);
    (support_code(&outcome), t0.elapsed().as_micros(), next)
}

/// Story 12.5: the time-driven root (creation, release, grace, recovery,
/// replenishment), its outcome reduced to its code.
#[inline(never)]
fn time_tick(bc: &mut Chain<'_>, now: u64) -> (u8, u64, NextCall) {
    let t0 = Instant::now();
    let (outcome, next) = bc.on_tick(now);
    (tick_code(&outcome), t0.elapsed().as_micros(), next)
}

/// The session clock of Story 12.5's CLOCK records: off until the first
/// CLOCK, which fixes `anchor` at its own `virtual_now`; then every record
/// runs at `anchor + offset`, the latest CLOCK's offset.
#[derive(Clone, Copy)]
struct Clock {
    anchor: Option<u64>,
    offset: u64,
}

impl Clock {
    const OFF: Clock = Clock {
        anchor: None,
        offset: 0,
    };

    fn now(&self, idx: u32) -> u64 {
        self.anchor
            .map_or(virtual_now(idx), |anchor| anchor + self.offset)
    }
}

/// The `next=` suffix of an `R` line inside a clock session: the returned
/// instant relative to the anchor, or `idle`; empty outside one.
struct Next(Option<(u64, NextCall)>);

impl core::fmt::Display for Next {
    fn fmt(&self, f: &mut core::fmt::Formatter<'_>) -> core::fmt::Result {
        match self.0 {
            None => Ok(()),
            Some((_, NextCall::Idle)) => f.write_str(" next=idle"),
            Some((anchor, NextCall::At(t))) => {
                write!(f, " next={}", (t as i64).wrapping_sub(anchor as i64))
            }
        }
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
        while let Some((_, next)) = record_at(offset) {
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

    let Some((identity, mut offset)) = record_at(0)
        .filter(|(r, _)| r.kind == KIND_IDENTITY && r.payload.len() == 4 + PRIVATE_KEY_SIZE)
    else {
        fail(0, "first record is not IDENTITY").await;
    };
    let (mut own_node_id, mut key) = identity_of(&identity);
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
        let Some((opening, after_opening)) = record_at(offset) else {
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
            if opening.payload.len() != 4 + PRIVATE_KEY_SIZE {
                fail(idx, "IDENTITY payload size").await;
            }
            (own_node_id, key) = identity_of(&opening);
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
        let chain_config = ChainConfiguration::new(NoopConfigChangeSink, Chain::BUILD_LIMITS);
        let bc = Blockchain::init(
            &mut slot,
            crypto,
            &mut storage,
            chain_config,
            own_node_id,
            NODE_ZERO_PUBLIC_KEY,
            BENCH_SEED,
        );
        // Load-bearing: keeps `slot` a field of this future (DEC-290).
        embassy_futures::yield_now().await;

        let (got, us) = time_restart(bc, virtual_now(idx));
        line(format_args!(
            "R {} {} {} {} us={}",
            idx, opening.kind, opening.expect, got, us
        ))
        .await;
        if opening.expect != 0 && opening.expect != got {
            fail(idx, "restart outcome").await;
        }
        offset = after_opening;
        idx += 1;
        let mut clock = Clock::OFF;

        while let Some((record, next)) = record_at(offset) {
            let now = clock.now(idx);
            let (code, us, returned) = match record.kind {
                KIND_ERASE | KIND_RESTART | KIND_IDENTITY => continue 'sessions,
                KIND_CLOCK => {
                    let Ok(bytes) = <[u8; 8]>::try_from(record.payload) else {
                        fail(idx, "CLOCK payload size").await;
                    };
                    clock.anchor.get_or_insert(virtual_now(idx));
                    clock.offset = u64::from_le_bytes(bytes);
                    line(format_args!("C {} {}", idx, clock.offset)).await;
                    offset = next;
                    idx += 1;
                    continue;
                }
                KIND_MARK => {
                    let label = core::str::from_utf8(record.payload).unwrap_or("?");
                    line(format_args!("M {} {}", idx, label)).await;
                    offset = next;
                    idx += 1;
                    continue;
                }
                KIND_BLOCK => {
                    let Ok(view) = BlockView::from_bytes(record.payload) else {
                        fail(idx, "block does not parse").await;
                    };
                    time_block(bc, view, now)
                }
                KIND_TX => {
                    let Some(view) = TransactionView::from_bytes(record.payload) else {
                        fail(idx, "transaction does not parse").await;
                    };
                    time_transaction(bc, view, now)
                }
                KIND_SUPPORT => {
                    let Some(view) = SupportView::from_bytes(record.payload) else {
                        fail(idx, "support does not parse").await;
                    };
                    time_support(bc, view, now)
                }
                KIND_TICK => time_tick(bc, now),
                _ => fail(idx, "unknown record kind").await,
            };
            let next_call = Next(clock.anchor.map(|anchor| (anchor, returned)));
            line(format_args!(
                "R {} {} {} {} us={}{}",
                idx, record.kind, record.expect, code, us, next_call
            ))
            .await;
            if record.expect != 0 && record.expect != code {
                fail(idx, "unexpected outcome").await;
            }
            offset = next;
            idx += 1;
        }
        break;
    }
    line(format_args!(
        "STACK core0 {}",
        stack_paint::used(stack_paint::core0_range())
    ))
    .await;
    line(format_args!("BENCH done")).await;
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
