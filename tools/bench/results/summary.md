# Story 12.3 — RP2040 unit times and full-size figures

Derived by `tools/bench/analyze.py` from the bench logs (DEC-414..417). Times are medians over
the runs; "by difference" names the two measurements it subtracts. Full-size figures are count
models at the default `W = 500`, `H = 50` on the production profile.

Runs: schnorr 4, bls-min-sig 1, bls-min-pk 1 main run(s); the evidence variant (D9)
once per scheme.

## Unit times

| Unit | How | schnorr | bls-min-sig | bls-min-pk |
|---|---|---:|---:|---:|
| Signature verification | tx accepted (anchor h, n = 80) − tx refused before any signature (anchor below window) | 235.9 ms | 13.42 s | 14.16 s |
| Creator signature | A #8 balance block (Ready) − B #5 block stored in Collecting | 249.8 ms | 13.42 s | 14.16 s |
| Registration signature | (A #2, 5 registrations − A #8) / 5 | 516.1 ms | 29.51 s | 31.15 s |
| Block read + parse (DEC-349 scan) | slope of n = 1 head extensions vs scan reads, W16 series (T) | 1.72 ms | 2.25 ms | 1.81 ms |
| — its standard error | least squares over the T points of all runs | 0.07 ms | 0.16 ms | 0.43 ms |
| — W8 series (S), for comparison | slope over 0–5 reads | 2.36 ms | 2.54 ms | 2.14 ms |
| — S and T pooled | slope | 1.86 ms | 2.38 ms | 2.28 ms |
| Head extension, 1 transfer, 0 reads | intercept of the W16 fit | 551.6 ms | 26.90 s | 28.39 s |
| Each further transfer in a block | (max-transfer block − 1-transfer block at the same reads) / (n − 1) | 237.9 ms | 13.42 s | 14.16 s |
| Balance block (creator signature only) | A #8 | 307.3 ms | 13.48 s | 14.22 s |
| Approval evidence check, 3 signers (m = 4) | A #14 evidence − A #8 balance block | 1.27 s | 17.60 s | 17.30 s |
| Evidence block, 3 signers (E3) | evidence variant, E3 #14 | 1.57 s | 31.06 s | 31.55 s |
| Evidence block, 4 signers, m = 6 (E4) | evidence variant, E4 #14 | 1.94 s | 33.06 s | 33.04 s |
| Per signer (upper bound) | E4 − E3 (also carries m 4 → 6 in the subgroup ranking) | 373.6 ms | 2.01 s | 1.49 s |
| Support, subgroup member | below-head walk + ranking + signature | 243.8 ms | 13.43 s | 14.17 s |
| Support, non-member | walk + ranking, no signature | 7.6 ms | 7.7 ms | 8.0 ms |
| Support, duplicate | dedupe hit | 0.7 ms | 0.8 ms | 0.8 ms |
| Pool block, 13 verified transfers | FR32 removal + expiry, FR15 over 36 Deferred, verified-bit skip | 402.3 ms | 13.55 s | 14.30 s |
| Pool block with an FR13 addendum | FR13 selection over the pool | 384.2 ms | 13.54 s | 14.29 s |
| Collecting-phase block (stored) | B #5 | 57.5 ms | 56.7 ms | 56.7 ms |
| Restart, non-signature work per block | restart − real verifications × sig − aggregate, per block (median of B, C; real count from the BLS run) | 37.9 ms | 0.0 ms | -2.2 ms |
| FR3 pass, W8 segment (12 blocks) | B #16, the block that completes acquisition | 4.30 s | 2.8 min | 2.9 min |
| FR3 pass, W16 segment (24 blocks) | C #33 | 9.51 s | 7.5 min | 7.8 min |
| Restart, genesis-anchored, 12 blocks | A | 7.33 s | 6.5 min | 6.9 min |
| Restart, window-anchored W8, 12 blocks | B (one evidence aggregate) | 4.61 s | 3.0 min | 3.1 min |
| Restart, window-anchored W16, 24 blocks | C (one evidence aggregate) | 9.65 s | 7.5 min | 7.8 min |

## Spread over repeated runs (D10)

- schnorr (4 runs), median [min – max]:
  - M tx accept anchor h x80: 236.1 ms [236.1 ms – 236.1 ms]
  - M tx reject anchor below window: 0.2 ms [0.1 ms – 0.2 ms]
  - A #2 tx: 2.89 s [2.89 s – 2.89 s]
  - A #8 balance: 307.3 ms [306.0 ms – 308.1 ms]
  - A #14 evidence: 1.58 s [1.57 s – 1.58 s]
  - A support member x3: 243.8 ms [243.8 ms – 244.0 ms]
  - A support non-member: 7.6 ms [7.5 ms – 7.6 ms]
  - A support duplicate: 0.7 ms [0.7 ms – 0.8 ms]
  - M #35 pool block 13 tx: 402.3 ms [400.0 ms – 403.4 ms]
  - M #36 pool block FR13: 384.2 ms [382.9 ms – 384.6 ms]
  - B #5 tx: 57.5 ms [56.7 ms – 57.8 ms]
  - B #16 balance: 4.30 s [4.29 s – 4.30 s]
  - C #33 config: 9.51 s [9.50 s – 9.51 s]
  - A restart genesis-anchored 12: 7.33 s [7.33 s – 7.33 s]
  - B restart window-anchored W8: 4.61 s [4.60 s – 4.61 s]
  - C restart window-anchored W16: 9.65 s [9.64 s – 9.65 s]
- bls-min-sig: one main run (BLS: the signature dominates every call; the transaction series give n = 80 / 12 per class).
- bls-min-pk: one main run (BLS: the signature dominates every call; the transaction series give n = 80 / 12 per class).

## Linearity against the counted verifications (AC6)

The model of a restart is `blocks × base + signatures × sig + aggregates × evidence check`. The counted
verifications (`counts.tsv`) over-count: the counters fire before a key lookup that may return early in the
pre-seed zone; the real count comes from the signature-bound BLS restart. The W16 / W8 ratio of the model is
compared with the measured ones; the restart is linear in verifications, not in blocks.

- schnorr: counted verifications W8 15 + 1 aggregate, W16 37 + 1 aggregate; real (from the BLS run) W8 12.0, W16 32.0; model ratio 2.13, measured restart 2.09, FR3 pass 2.21; per-block base W8 41.7 ms, W16 34.1 ms.
- bls-min-sig: counted verifications W8 15 + 1 aggregate, W16 37 + 1 aggregate; real (from the BLS run) W8 12.0, W16 32.0; model ratio 2.50, measured restart 2.50, FR3 pass 2.70; per-block base W8 -0.0 ms, W16 0.0 ms.
- bls-min-pk: counted verifications W8 15 + 1 aggregate, W16 37 + 1 aggregate; real (from the BLS run) W8 12.0, W16 32.0; model ratio 2.51, measured restart 2.51, FR3 pass 2.72; per-block base W8 -2.3 ms, W16 -2.0 ms.

## Full-size figures (W = 500, H = 50)

| Item | Count model | schnorr | bls-min-sig | bls-min-pk |
|---|---|---:|---:|---:|
| DEC-349 scan, worst case per transaction block | `(W − 1)` reads × read (± 2 SE) | 857.5 ms ± 72.7 ms | 1.12 s ± 158.3 ms | 903.1 ms ± 427.2 ms |
| One approval-evidence check at r_eff = 40 | 3-signer check + 37 × per signer | 15.09 s | 1.5 min | 1.2 min |
| DEC-319 restart, 1 signature per block | 550 × (1 sig + read + base) + 25 aggregates + 25 × W reads | 9.2 min | 2.7 h | 2.7 h |
| DEC-319 restart, 3 signatures per block | 550 × (3 sig + read + base) + 25 aggregates + 25 × W reads | 13.5 min | 6.8 h | 7.0 h |
| DEC-319 restart, 19 signatures per block | 550 × (19 sig + read + base) + 25 aggregates + 25 × W reads | 48.1 min | 39.6 h | 41.6 h |
| Worst-case DEC-349 scans on top of a restart | 550 × (W − 1) reads | 7.9 min | 10.3 min | 8.3 min |
| Below-head walk at depth H | `2H` reads × read | 171.9 ms | 224.7 ms | 181.0 ms |
| Ready-entry recount over W headers | `W` reads × read (upper bound) | 859.3 ms | 1.12 s | 904.9 ms |
| Transaction intake (one signature) | measured | 236.1 ms | 13.42 s | 14.16 s |
| Full pool re-verification after a switch (DEC-375) | 128 × sig | 30.20 s | 28.6 min | 30.2 min |

The 25 aggregates: DEC-396, at most `floor(H/2)` evidence blocks in a restart's top `H`, each checked at
`r_eff = 40` signers: the measured 3-signer check plus 37 × the measured per-signer step (E4 − E3, an upper
bound: it also carries the subgroup ranking of `m = 6` against `m = 4`). Each also walks `A'` over `W` headers.
`base` is the restart's non-signature work per block: the restart minus its real verifications (counted from
the signature-bound BLS restart) and its aggregate check.

## Not isolated by the inputs (reported as enclosing calls)

- FR32 step (3) per pool entry, the verified-entry lookup per transaction, FR15 per Deferred entry, FR13 per candidate: the inputs give each only inside a pool block (`M #35`, `M #36`), whose time is one creator signature plus ~0.1 s; reported as those enclosing calls (DEC-415).
- The vote engine's per-node passes and the DEC-349 same-key comparisons: inside the "each further transfer" cost, which equals the signature within ~2 ms.
- SHA-256 alone: inside the node-seed derivation (one SHA-256 + 32 RoscRng bytes, ~0.33 ms).

## Core 0 painted high-water

schnorr: 35604 B, bls-min-sig: 61952 B, bls-min-pk: 64128 B
