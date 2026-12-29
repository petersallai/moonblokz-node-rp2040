//! The replay of the generated records (Stories 12.3, 12.5, 11.5): one public
//! call of the blockchain for each, timed, its answer reduced to a digest. The
//! bench uses it on the board, `tools/parity` on the computer and on the
//! emulated 32-bit processor, so the three play the same code.
//!
//! Record format: `kind u8, expect u8, len u16 LE, payload`; the kinds and
//! their payloads are described in moonblokz-blockchain's `bench_inputs.rs`,
//! which writes them.
//!
//! The including file supplies `profile`, the blockchain's types through it,
//! and `micros()`.

use core::fmt::{self, Write};
use core::mem::MaybeUninit;

use moonblokz_blockchain::{
    Blockchain, HeldReason, InitOutcome, LocalRejectReason, LocalTransactionOutcome, NextCall,
    ReceiveBlockOutcome, ReceiveSupportOutcome, ReceiveTransactionOutcome, RejectReason,
    ReplenishmentRequestOutcome, StoredBlock, SupportView, TickOutcome, TransactionState,
    TxStateQueryError,
};
use moonblokz_chain_types::{BlockView, MAX_BLOCK_SIZE, TransactionView, calculate_hash};
use moonblokz_configuration::{ChainConfiguration, NoopConfigChangeSink};
use moonblokz_crypto::{Crypto, PRIVATE_KEY_SIZE, PUBLIC_KEY_SIZE};

use super::micros;
use super::profile::*;

/// A fixed construction seed: the bench replays, it does not need freshness
/// (DEC-377 (S3) is the production seed; its cost is timed separately).
const BENCH_SEED: [u8; 32] = [0x5A; 32];

pub const KIND_IDENTITY: u8 = 0x01;
pub const KIND_MARK: u8 = 0x02;
const KIND_BLOCK: u8 = 0x10;
const KIND_TX: u8 = 0x11;
const KIND_SUPPORT: u8 = 0x12;
const KIND_TICK: u8 = 0x13;
const KIND_GENESIS: u8 = 0x14;
const KIND_LOCAL_TX: u8 = 0x15;
const KIND_REQUEST: u8 = 0x16;
const KIND_STORED: u8 = 0x17;
const KIND_STATE: u8 = 0x18;
const KIND_BALANCE: u8 = 0x19;
const KIND_UTXOS: u8 = 0x1A;
const KIND_BY_HASH: u8 = 0x1B;
const KIND_BY_SEQUENCE: u8 = 0x1C;
pub const KIND_RESTART: u8 = 0x20;
pub const KIND_ERASE: u8 = 0x21;
pub const KIND_CLOCK: u8 = 0x22;

pub type Chain<'s> = Blockchain<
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

/// One record of `inputs.bin`.
pub struct Record {
    pub kind: u8,
    pub expect: u8,
    pub payload: &'static [u8],
}

/// The record at `offset` and the offset after it.
pub fn record_at(inputs: &'static [u8], offset: usize) -> Option<(Record, usize)> {
    let header = inputs.get(offset..offset + 4)?;
    let len = u16::from_le_bytes([header[2], header[3]]) as usize;
    let payload = inputs.get(offset + 4..offset + 4 + len)?;
    Some((
        Record {
            kind: header[0],
            expect: header[1],
            payload,
        },
        offset + 4 + len,
    ))
}

/// An IDENTITY record's node id and private key; `None` for any other record.
pub fn identity_of(record: &Record) -> Option<(u32, [u8; PRIVATE_KEY_SIZE])> {
    if record.kind != KIND_IDENTITY {
        return None;
    }
    let (id, key) = record.payload.split_first_chunk()?;
    Some((u32::from_le_bytes(*id), key.try_into().ok()?))
}

/// A node on the production profile, built in place over `storage`.
pub fn node<'a, 's>(
    slot: &'a mut MaybeUninit<Chain<'s>>,
    storage: &'s mut NodeStorage,
    crypto: Crypto,
    own_node_id: u32,
    node_zero_public_key: [u8; PUBLIC_KEY_SIZE],
) -> &'a mut Chain<'s> {
    Blockchain::init(
        slot,
        crypto,
        storage,
        ChainConfiguration::new(NoopConfigChangeSink, Chain::BUILD_LIMITS),
        own_node_id,
        node_zero_public_key,
        BENCH_SEED,
    )
}

/// The clock record `idx` runs at outside a CLOCK session (Story 8.4): one
/// step of 2^32 ms per record, past any FR9 wait (ID 1 is a `u32` of ms), so
/// no block is paced — the generator's expected outcomes are unpaced, and the
/// bench times the per-block step, not the wait. Inside a CLOCK session (Story
/// 12.5) [`Clock::now`] applies instead.
fn virtual_now(idx: u32) -> u64 {
    (u64::from(idx) + 1) << 32
}

/// The session clock of Story 12.5's CLOCK records: off until the first
/// CLOCK, which fixes `anchor` at its own `virtual_now`; then every record
/// runs at `anchor + offset`, the latest CLOCK's offset.
#[derive(Clone, Copy)]
pub struct Clock {
    anchor: Option<u64>,
    pub offset: u64,
}

impl Clock {
    pub const OFF: Clock = Clock {
        anchor: None,
        offset: 0,
    };

    pub fn now(&self, idx: u32) -> u64 {
        self.anchor
            .map_or(virtual_now(idx), |anchor| anchor + self.offset)
    }

    /// Takes the CLOCK record `idx`; `None` if it is malformed.
    pub fn set(&mut self, idx: u32, record: &Record) -> Option<()> {
        self.offset = u64::from_le_bytes(record.payload.try_into().ok()?);
        self.anchor.get_or_insert(virtual_now(idx));
        Some(())
    }
}

/// A hash over text, chained piece by piece as the text is written, so it also
/// depends on the pieces: both sides of a comparison need the same compiler.
/// It is the digest of an answer: its `Debug` text (DEC-661), so a new variant or field
/// joins by itself.
pub struct Digest([u8; 32]);

impl Digest {
    pub const fn new() -> Self {
        Self([0; 32])
    }

    /// Adds the digest of one answer.
    pub fn add(&mut self, digest: u32) {
        // Writing into a hash cannot fail.
        let _ = write!(self, "{digest:08x}");
    }

    pub fn short(&self) -> u32 {
        let [a, b, c, d, ..] = self.0;
        u32::from_be_bytes([a, b, c, d])
    }
}

impl Write for Digest {
    fn write_str(&mut self, text: &str) -> fmt::Result {
        for part in text.as_bytes().chunks(64) {
            let mut all = [0u8; 96];
            all[..32].copy_from_slice(&self.0);
            all[32..32 + part.len()].copy_from_slice(part);
            self.0 = calculate_hash(&all[..32 + part.len()]);
        }
        Ok(())
    }
}

/// The digest of one answer with its `NextCall`. Out of line: the text is made
/// after the call, beside its frames and not below them.
#[inline(never)]
fn digest_of(answer: fmt::Arguments<'_>, next: Option<&NextCall>) -> u32 {
    let mut digest = Digest::new();
    // Writing into a hash cannot fail.
    let _ = digest.write_fmt(answer);
    let _ = match next {
        Some(NextCall::At(at)) => write!(digest, " at {at}"),
        Some(NextCall::Idle) => write!(digest, " idle"),
        None => Ok(()),
    };
    digest.short()
}

/// A block in an answer: the hash of its bytes.
fn block_hash(view: BlockView<'_>) -> [u8; 32] {
    calculate_hash(view.serialized_bytes())
}

/// What one record gave.
pub struct Answer {
    /// The outcome code.
    pub code: u8,
    pub us: u64,
    pub digest: u32,
    next: Option<NextCall>,
}

impl Answer {
    fn new(us: u64, code: u8, answer: fmt::Arguments<'_>, next: Option<NextCall>) -> Self {
        Self {
            code,
            us,
            digest: digest_of(answer, next.as_ref()),
            next,
        }
    }

    /// The rest of its `R` line.
    pub fn line(&self, clock: &Clock) -> Line<'_> {
        Line(self, clock.anchor)
    }
}

/// `us=`, in a clock session `next=`, the returned instant relative to the
/// anchor or `idle`, and the digest.
pub struct Line<'a>(&'a Answer, Option<u64>);

impl fmt::Display for Line<'_> {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        let Self(answer, anchor) = self;
        write!(f, "us={}", answer.us)?;
        match (anchor, &answer.next) {
            (Some(_), Some(NextCall::Idle)) => f.write_str(" next=idle")?,
            (Some(anchor), Some(NextCall::At(t))) => {
                write!(f, " next={}", (*t as i64).wrapping_sub(*anchor as i64))?
            }
            _ => {}
        }
        write!(f, " d={:08x}", answer.digest)
    }
}

/// Runs the record on the node. `given` is the last block it gave out to be
/// sent. An error names what is wrong with the record.
pub fn call(
    bc: &mut Chain<'_>,
    record: &Record,
    now: u64,
    given: &mut Option<StoredBlock>,
) -> Result<Answer, &'static str> {
    let bytes = record.payload;
    Ok(match record.kind {
        KIND_ERASE | KIND_RESTART => time_restart(bc, now).answer(init_code),
        KIND_BLOCK => {
            let view = BlockView::from_bytes(bytes);
            time_block(bc, view.map_err(|_| "block does not parse")?, now).answer(block_code)
        }
        KIND_TX => {
            let view = TransactionView::from_bytes(bytes);
            time_transaction(bc, view.ok_or("transaction does not parse")?, now)
                .answer(transaction_code)
        }
        KIND_SUPPORT => {
            let view = SupportView::from_bytes(bytes);
            time_support(bc, view.ok_or("support does not parse")?, now).answer(support_code)
        }
        KIND_TICK => {
            let Timed(outcome, next, us) = time_tick(bc, now);
            let code = tick_code(&outcome);
            let answer = Answer::new(us, code, format_args!("{outcome:?}"), Some(next));
            if let TickOutcome::SendCreatedBlock(stored) | TickOutcome::RelayReleasedBlock(stored) =
                outcome
            {
                *given = Some(stored);
            }
            answer
        }
        _ => time_other(bc, record, now, given)?,
    })
}

/// An outcome, its `NextCall`, and the time of the call.
struct Timed<T>(T, NextCall, u64);

impl<T: fmt::Debug> Timed<T> {
    fn answer(self, code: impl FnOnce(&T) -> u8) -> Answer {
        let Self(outcome, next, us) = self;
        Answer::new(us, code(&outcome), format_args!("{outcome:?}"), Some(next))
    }
}

// One timed call each, out of line and with nothing beside it: their frames are
// the roots `footprint.py --bench-inputs` measures, so each entry point's node
// peak is its own (Story 12.3 AC7). The caller makes the digest.

#[inline(never)]
fn time_restart(bc: &mut Chain<'_>, now: u64) -> Timed<InitOutcome> {
    let t0 = micros();
    let (outcome, next) = bc.initialize_from_storage(now);
    Timed(outcome, next, micros() - t0)
}

#[inline(never)]
fn time_block(bc: &mut Chain<'_>, view: BlockView<'_>, now: u64) -> Timed<ReceiveBlockOutcome> {
    let t0 = micros();
    let (outcome, next) = bc.receive_block(view, now);
    Timed(outcome, next, micros() - t0)
}

#[inline(never)]
fn time_transaction(
    bc: &mut Chain<'_>,
    view: TransactionView<'_>,
    now: u64,
) -> Timed<ReceiveTransactionOutcome> {
    let t0 = micros();
    let (outcome, next) = bc.receive_transaction(view, now);
    Timed(outcome, next, micros() - t0)
}

#[inline(never)]
fn time_support(
    bc: &mut Chain<'_>,
    view: SupportView<'_>,
    now: u64,
) -> Timed<ReceiveSupportOutcome> {
    let t0 = micros();
    let (outcome, next) = bc.receive_support(view, now);
    Timed(outcome, next, micros() - t0)
}

/// Story 12.5: the time-driven root (creation, release, grace, recovery,
/// replenishment).
#[inline(never)]
fn time_tick(bc: &mut Chain<'_>, now: u64) -> Timed<TickOutcome> {
    let t0 = micros();
    let (outcome, next) = bc.on_tick(now);
    Timed(outcome, next, micros() - t0)
}

fn init_code(outcome: &InitOutcome) -> u8 {
    match outcome {
        InitOutcome::StartedCollecting => 1,
        InitOutcome::ResumedReady => 2,
        InitOutcome::ResumedCollecting => 3,
        InitOutcome::Rejected(_) => 4,
    }
}

fn block_code(outcome: &ReceiveBlockOutcome) -> u8 {
    use ReceiveBlockOutcome as O;
    match outcome {
        O::DuplicateKnown => 1,
        O::AcceptedSilently => 2,
        O::AcceptedAndSendSupport(_) => 3,
        O::AcceptedAndSendReDisseminatedTx(_) => 4,
        O::Rejected(RejectReason::OutOfWindow) => 5,
        O::Rejected(RejectReason::InvalidEvidence) => 6,
        O::Rejected(RejectReason::Unstorable) => 7,
        O::Deferred { .. } => 8,
    }
}

fn transaction_code(outcome: &ReceiveTransactionOutcome) -> u8 {
    use ReceiveTransactionOutcome as O;
    match outcome {
        O::NotReady => 1,
        O::AcceptedToMempool => 2,
        O::AlreadyConfirmed => 3,
        O::DuplicateInMempool => 4,
        O::Deferred => 5,
        O::Rejected => 6,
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

fn local_code(outcome: &LocalTransactionOutcome) -> u8 {
    use LocalRejectReason as R;
    match outcome {
        LocalTransactionOutcome::Created => 1,
        LocalTransactionOutcome::Held(HeldReason::Waiting) => 2,
        LocalTransactionOutcome::Held(HeldReason::NotChecked) => 3,
        LocalTransactionOutcome::Rejected(R::NotReady) => 4,
        LocalTransactionOutcome::Rejected(R::AlreadyConfirmed) => 5,
        LocalTransactionOutcome::Rejected(R::DuplicateInMempool) => 6,
        LocalTransactionOutcome::Rejected(R::OutputUnavailable) => 7,
        LocalTransactionOutcome::Rejected(R::Invalid) => 8,
        LocalTransactionOutcome::Rejected(R::MempoolFull) => 9,
    }
}

fn request_code(outcome: &ReplenishmentRequestOutcome) -> u8 {
    match outcome {
        ReplenishmentRequestOutcome::NotReady => 1,
        ReplenishmentRequestOutcome::Nothing => 2,
        ReplenishmentRequestOutcome::SendTransaction(_) => 3,
    }
}

fn state_code(state: &Result<TransactionState, TxStateQueryError>) -> u8 {
    match state {
        Err(_) => 1,
        Ok(TransactionState::Unknown) => 2,
        Ok(TransactionState::InMempool) => 3,
        Ok(TransactionState::Confirmed { .. }) => 4,
    }
}

/// The calls of Story 11.5. A read has the code 1 if it succeeds and 2 if not.
/// Every time is taken before the digest is made.
#[inline(never)]
fn time_other(
    bc: &mut Chain<'_>,
    record: &Record,
    now: u64,
    given: &Option<StoredBlock>,
) -> Result<Answer, &'static str> {
    const SHORT: &str = "payload size";
    let bytes = record.payload;
    let number = || bytes.try_into().map(u32::from_le_bytes).map_err(|_| SHORT);
    let transaction = || TransactionView::from_bytes(bytes).ok_or("transaction does not parse");
    let mut buf = [0u8; MAX_BLOCK_SIZE];
    let read = |ok: bool| if ok { 1 } else { 2 };
    let t0 = micros();
    let passed = || micros() - t0;
    Ok(match record.kind {
        KIND_GENESIS => {
            let (currency, config) = bytes.split_first_chunk().ok_or(SHORT)?;
            let founded = bc.process_genesis(u64::from_le_bytes(*currency), config);
            let us = passed();
            let blocks = founded.map_err(|_| "genesis refused")?;
            let hashes = (
                block_hash(blocks.block_zero.view()),
                block_hash(blocks.block_one.view()),
            );
            Answer::new(us, 1, format_args!("{hashes:?}"), None)
        }
        KIND_LOCAL_TX => {
            let (outcome, next) = bc.submit_local_transaction(transaction()?, now);
            let (us, code) = (passed(), local_code(&outcome));
            Answer::new(us, code, format_args!("{outcome:?}"), Some(next))
        }
        KIND_REQUEST => {
            let mut held = [0u32; MEMPOOL_MAX_ENTRIES];
            let (words, []) = bytes.as_chunks() else {
                return Err(SHORT);
            };
            let (requester, words) = words.split_first().ok_or(SHORT)?;
            let held = held.get_mut(..words.len()).ok_or(SHORT)?;
            for (held, word) in held.iter_mut().zip(words) {
                *held = u32::from_le_bytes(*word);
            }
            let (outcome, next) =
                bc.receive_replenishment_request(u32::from_le_bytes(*requester), held, now);
            let (us, code) = (passed(), request_code(&outcome));
            Answer::new(us, code, format_args!("{outcome:?}"), Some(next))
        }
        KIND_STORED => {
            let stored = given.as_ref().ok_or("no block to be sent")?;
            let block = bc.stored_block(stored, &mut buf);
            let us = passed();
            let block = block.map(block_hash);
            Answer::new(us, read(block.is_some()), format_args!("{block:?}"), None)
        }
        KIND_STATE => {
            let state = bc.query_transaction_state(&transaction()?);
            let us = passed();
            Answer::new(us, state_code(&state), format_args!("{state:?}"), None)
        }
        KIND_BALANCE => {
            let balance = bc.query_balance(number()?);
            let us = passed();
            Answer::new(us, read(balance.is_ok()), format_args!("{balance:?}"), None)
        }
        KIND_UTXOS => {
            let address = bytes.try_into().map_err(|_| SHORT)?;
            // Once for the time, once for the digest.
            let _ = bc.query_address_utxos(address, |utxo| {
                core::hint::black_box(utxo);
            });
            let us = passed();
            let mut all = Digest::new();
            let end = bc.query_address_utxos(address, |utxo| {
                // Writing into a hash cannot fail.
                let _ = write!(all, "{utxo:?}");
            });
            let all = all.short();
            Answer::new(
                us,
                read(end.is_ok()),
                format_args!("{end:?} {all:08x}"),
                None,
            )
        }
        KIND_BY_HASH | KIND_BY_SEQUENCE => {
            let block = if record.kind == KIND_BY_HASH {
                bc.query_block_by_hash(bytes.try_into().map_err(|_| SHORT)?, &mut buf)
            } else {
                bc.query_block_by_sequence(number()?, &mut buf)
            };
            let us = passed();
            let block = block.map(block_hash);
            Answer::new(us, read(block.is_ok()), format_args!("{block:?}"), None)
        }
        _ => return Err("unknown record kind"),
    })
}

// Run in `tools/parity`, with this computer as the target:
// `MOONBLOKZ_BENCH_INPUTS=… cargo test --features schnorr --target <this computer>`.
#[cfg(test)]
mod tests {
    use super::*;

    /// Two sides that leave the same thing out would agree, so the comparison
    /// itself cannot show that a digest covers everything.
    #[test]
    fn a_digest_covers_the_answer_and_its_next_call() {
        let deferred = |last: u8| ReceiveBlockOutcome::Deferred {
            remaining_wait_time_ms: u64::from(last) << 32,
        };
        let of = |last, next: Option<NextCall>| {
            let outcome = deferred(last);
            Answer::new(0, 8, format_args!("{outcome:?}"), next).digest
        };
        let all = [
            of(1, None),
            of(2, None),
            of(1, Some(NextCall::Idle)),
            of(1, Some(NextCall::At(5))),
            of(1, Some(NextCall::At(5 + (1 << 32)))),
        ];
        for (at, digest) in all.iter().enumerate() {
            assert!(!all[..at].contains(digest), "{at}");
        }
    }

    /// A long text counts to its last byte, and so does the order of answers.
    #[test]
    fn a_digest_covers_the_whole_text() {
        let of = |text: &str| {
            let mut digest = Digest::new();
            digest.write_str(text).expect("a hash takes any text");
            digest.short()
        };
        let long = "x".repeat(200);
        assert_ne!(of(&long), of(&(long[1..].to_owned() + "y")));
        let both = |a, b| {
            let mut digest = Digest::new();
            digest.add(a);
            digest.add(b);
            digest.short()
        };
        assert_ne!(both(1, 2), both(2, 1));
    }

    /// A block counts with its signature at the end.
    #[test]
    fn a_block_counts_with_all_its_bytes() {
        let mut offset = 0;
        while let Some((record, next)) = record_at(crate::INPUTS, offset) {
            if record.kind == KIND_BLOCK {
                let mut bytes = record.payload.to_vec();
                let whole = block_hash(BlockView::from_bytes(&bytes).ok().expect("a block"));
                *bytes.last_mut().expect("a signature") ^= 1;
                let other = block_hash(BlockView::from_bytes(&bytes).ok().expect("a block"));
                assert_ne!(whole, other);
                return;
            }
            offset = next;
        }
        panic!("no block in the inputs");
    }
}
