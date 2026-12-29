//! Replays the bench inputs with the bench's own code and profile, on the
//! computer or in QEMU (`mps2-an385`, `thumbv6m`), over a storage in RAM, and
//! prints the bench's `R` and `DIGEST` lines (Story 11.5, DEC-662). `bench.py`
//! builds and runs it.

#![cfg_attr(target_os = "none", no_std, no_main)]

#[path = "../../../src/profile.rs"]
mod profile;
#[path = "../../../src/replay.rs"]
mod replay;

use core::mem::MaybeUninit;

use moonblokz_blockchain::StoredBlock;
use moonblokz_crypto::{Crypto, CryptoTrait, PUBLIC_KEY_SIZE};
use moonblokz_storage::{INIT_PARAMS_SIZE, StorageTrait};
use profile::NodeStorage;
use replay::*;

static INPUTS: &[u8] = include_bytes!(concat!(env!("MOONBLOKZ_BENCH_INPUTS"), "/inputs.bin"));
const NODE_ZERO_PUBLIC_KEY: [u8; PUBLIC_KEY_SIZE] =
    *include_bytes!(concat!(env!("MOONBLOKZ_BENCH_INPUTS"), "/node-zero.pk"));

/// Nothing is timed here.
fn micros() -> u64 {
    0
}

/// Replays all records.
fn run(storage: &mut NodeStorage, say: fn(core::fmt::Arguments<'_>)) {
    let (mut offset, mut idx) = (0, 0u32);
    let mut identity = None;
    let mut whole = Digest::new();
    'sessions: while let Some((opening, after)) = record_at(INPUTS, offset) {
        if matches!(opening.kind, KIND_IDENTITY | KIND_MARK) {
            identity = identity_of(&opening).or(identity);
            offset = after;
            idx += 1;
            continue;
        }
        let (own_node_id, key) = identity.expect("IDENTITY first");
        match opening.kind {
            KIND_ERASE => assert!(
                storage
                    .init(key, own_node_id, [0; INIT_PARAMS_SIZE])
                    .is_ok()
            ),
            kind => assert_eq!(kind, KIND_RESTART, "record {idx} opens a session"),
        }
        let mut slot = MaybeUninit::uninit();
        let crypto = Crypto::new(key).ok().expect("a key");
        let bc = node(
            &mut slot,
            storage,
            crypto,
            own_node_id,
            NODE_ZERO_PUBLIC_KEY,
        );
        let mut clock = Clock::OFF;
        let mut given: Option<StoredBlock> = None;
        let mut opened = false;
        while let Some((record, next)) = record_at(INPUTS, offset) {
            match record.kind {
                KIND_IDENTITY => continue 'sessions,
                KIND_ERASE | KIND_RESTART if opened => continue 'sessions,
                KIND_MARK => {}
                KIND_CLOCK => clock.set(idx, &record).expect("a CLOCK"),
                kind => {
                    let answer = call(bc, &record, clock.now(idx), &mut given)
                        .unwrap_or_else(|what| panic!("record {idx}: {what}"));
                    whole.add(answer.digest);
                    let (expect, code) = (record.expect, answer.code);
                    say(format_args!(
                        "R {idx} {kind} {expect} {code} {}",
                        answer.line(&clock)
                    ));
                    assert!(expect == 0 || expect == code, "record {idx}");
                }
            }
            opened = true;
            offset = next;
            idx += 1;
        }
        break;
    }
    assert_eq!(offset, INPUTS.len(), "record {idx} is cut off");
    say(format_args!("DIGEST {:08x}", whole.short()));
}

#[cfg(not(target_os = "none"))]
fn main() {
    use std::sync::atomic::{AtomicU32, Ordering};
    /// Formats every log record, counts it and throws it away.
    struct Formats;
    static LOGGED: AtomicU32 = AtomicU32::new(0);
    impl log::Log for Formats {
        fn enabled(&self, _: &log::Metadata<'_>) -> bool {
            true
        }
        fn log(&self, record: &log::Record<'_>) {
            std::hint::black_box(record.args().to_string());
            LOGGED.fetch_add(1, Ordering::Relaxed);
        }
        fn flush(&self) {}
    }
    log::set_logger(&Formats).expect("the first logger");
    log::set_max_level(log::LevelFilter::Trace);
    // The storage is 2 MB, and it is built on the stack.
    std::thread::Builder::new()
        .stack_size(64 << 20)
        .spawn(|| run(&mut NodeStorage::new(), |line| println!("{line}")))
        .expect("a thread")
        .join()
        .expect("the replay ends");
    println!("LOGGED {}", LOGGED.load(Ordering::Relaxed));
}

/// The emulated board: its output and its end go through semihosting. The
/// storage crate brings in `embassy-rp`, which rules out the crates that do
/// this, and wants a table of interrupts.
#[cfg(target_os = "none")]
mod board {
    use core::fmt::Write;
    use core::mem::MaybeUninit;

    use super::{NodeStorage, run};

    const WRITE_TEXT: u32 = 0x04;
    const EXIT: u32 = 0x18;
    const ENDED: usize = 0x20026;
    const FAILED: usize = 0x20023;

    fn host(operation: u32, argument: usize) {
        // SAFETY: a semihosting call; QEMU reads the text and changes r0 only.
        unsafe { core::arch::asm!("bkpt 0xAB", inout("r0") operation => _, in("r1") argument) }
    }

    struct Host;

    impl Write for Host {
        fn write_str(&mut self, text: &str) -> core::fmt::Result {
            for part in text.as_bytes().chunks(63) {
                let mut ended_by_zero = [0u8; 64];
                ended_by_zero[..part.len()].copy_from_slice(part);
                host(WRITE_TEXT, ended_by_zero.as_ptr() as usize);
            }
            Ok(())
        }
    }

    fn say(line: core::fmt::Arguments<'_>) {
        // Writing to the host cannot fail.
        let _ = writeln!(Host, "{line}");
    }

    #[panic_handler]
    fn panic(info: &core::panic::PanicInfo<'_>) -> ! {
        say(format_args!("FAIL {info}"));
        loop {
            host(EXIT, FAILED);
        }
    }

    /// The default one would wait for ever.
    #[cortex_m_rt::exception]
    unsafe fn HardFault(frame: &cortex_m_rt::ExceptionFrame) -> ! {
        say(format_args!("FAIL hard fault at {:#x}", frame.pc()));
        loop {
            host(EXIT, FAILED);
        }
    }

    #[unsafe(link_section = ".vector_table.interrupts")]
    #[unsafe(no_mangle)]
    static __INTERRUPTS: [usize; 32] = [0; 32];

    #[cortex_m_rt::entry]
    fn main() -> ! {
        static mut STORAGE: MaybeUninit<NodeStorage> = MaybeUninit::uninit();
        run(STORAGE.write(NodeStorage::new()), say);
        loop {
            host(EXIT, ENDED);
        }
    }
}
