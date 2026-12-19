# Story 12.3 — RP2040 unit times and full-size figures

Derived by `tools/bench/analyze.py` from the bench logs (DEC-414..417). Times are medians over
the runs; "by difference" names the two measurements it subtracts. Full-size figures are count
models at the default `W = 500`, `H = 50` on the production profile.

Runs: schnorr 5, bls-min-sig 2, bls-min-pk 1 main run(s); the evidence variant (D9)
once per scheme.

## Unit times

| Unit | How | schnorr | bls-min-sig | bls-min-pk |
|---|---|---:|---:|---:|
| Signature verification | tx accepted (anchor h, n = 80) − tx refused before any signature (anchor below window) | 235.9 ms | 13.41 s | 14.16 s |
| Creator signature | A #8 balance block (Ready) − B #5 block stored in Collecting | 249.2 ms | 13.42 s | 14.16 s |
| Registration signature | (A #2, 5 registrations − A #8) / 5 | 516.3 ms | 29.50 s | 31.15 s |
| Block read + parse (DEC-349 scan) | slope of n = 1 head extensions vs scan reads, W16 series (T) | 1.77 ms | 2.25 ms | 1.81 ms |
| — its standard error | least squares over the T points of all runs | 0.08 ms | 0.16 ms | 0.43 ms |
| — W8 series (S), for comparison | slope over 0–5 reads | 2.35 ms | 2.43 ms | 2.14 ms |
| — S and T pooled | slope | 1.89 ms | 3.11 ms | 2.28 ms |
| Head extension, 1 transfer, 0 reads | intercept of the W16 fit | 551.4 ms | 26.90 s | 28.39 s |
| Each further transfer in a block | (max-transfer block − 1-transfer block at the same reads) / (n − 1) | 237.9 ms | 13.42 s | 14.16 s |
| Balance block (creator signature only) | A #8 | 306.6 ms | 13.47 s | 14.22 s |
| Approval evidence check, 3 signers (m = 4) | A #14 evidence − A #8 balance block | 1.27 s | 17.59 s | 17.30 s |
| Evidence block, 3 signers (E3) | evidence variant, E3 #14 | 1.57 s | 31.06 s | 31.55 s |
| Evidence block, 4 signers, m = 6 (E4) | evidence variant, E4 #14 | 1.94 s | 33.06 s | 33.04 s |
| Per signer (upper bound) | E4 − E3 (also carries m 4 → 6 in the subgroup ranking) | 373.6 ms | 2.01 s | 1.49 s |
| Support, subgroup member | below-head walk + ranking + signature | 243.8 ms | 13.42 s | 14.17 s |
| Support, non-member | walk + ranking, no signature | 7.6 ms | 7.7 ms | 8.0 ms |
| Support, duplicate | dedupe hit | 0.7 ms | 0.8 ms | 0.8 ms |
| Pool block, 13 verified transfers | FR32 removal + expiry, FR15 over 36 Deferred, verified-bit skip | 402.8 ms | 13.55 s | 14.30 s |
| Pool block with an FR13 addendum | FR13 selection over the pool | 384.5 ms | 13.54 s | 14.29 s |
| Collecting-phase block (stored) | B #5 | 57.4 ms | 56.7 ms | 56.7 ms |
| Restart, non-signature work per block | restart − real verifications × sig − aggregate, per block (median of B, C; real count from the BLS run) | 37.7 ms | 0.0 ms | -8.8 ms |
| FR3 pass, W8 segment (12 blocks) | B #16, the block that completes acquisition | 4.30 s | 2.8 min | 2.9 min |
| FR3 pass, W16 segment (24 blocks) | C #33 | 9.51 s | 7.5 min | 7.8 min |
| Restart, genesis-anchored, 12 blocks | A | 7.33 s | 3.8 min | 6.9 min |
| Restart, window-anchored W8, 12 blocks | B (one evidence aggregate) | 4.61 s | 3.0 min | 3.1 min |
| Restart, window-anchored W16, 24 blocks | C (one evidence aggregate) | 9.65 s | 7.5 min | 7.8 min |

## Spread over repeated runs (D10)

- schnorr (5 runs), median [min – max]:
  - M tx accept anchor h x80: 236.1 ms [236.1 ms – 236.1 ms]
  - M tx reject anchor below window: 0.2 ms [0.1 ms – 0.2 ms]
  - A #2 tx: 2.89 s [2.89 s – 2.89 s]
  - A #8 balance: 306.6 ms [305.7 ms – 308.1 ms]
  - A #14 evidence: 1.58 s [1.57 s – 1.58 s]
  - A support member x3: 243.8 ms [243.8 ms – 244.0 ms]
  - A support non-member: 7.6 ms [7.5 ms – 7.6 ms]
  - A support duplicate: 0.7 ms [0.7 ms – 0.8 ms]
  - M #35 pool block 13 tx: 402.8 ms [400.0 ms – 403.4 ms]
  - M #36 pool block FR13: 384.5 ms [382.9 ms – 386.0 ms]
  - B #5 tx: 57.4 ms [55.3 ms – 57.8 ms]
  - B #16 balance: 4.30 s [4.29 s – 4.30 s]
  - C #33 config: 9.51 s [9.50 s – 9.51 s]
  - A restart genesis-anchored 12: 7.33 s [1.75 s – 7.33 s]
  - B restart window-anchored W8: 4.61 s [4.60 s – 4.61 s]
  - C restart window-anchored W16: 9.65 s [9.64 s – 9.65 s]
- bls-min-sig (2 runs), median [min – max]:
  - M tx accept anchor h x80: 13.41 s [13.41 s – 13.42 s]
  - M tx reject anchor below window: 0.2 ms [0.1 ms – 0.2 ms]
  - A #2 tx: 2.7 min [2.7 min – 2.7 min]
  - A #8 balance: 13.47 s [13.47 s – 13.48 s]
  - A #14 evidence: 31.07 s [31.06 s – 31.08 s]
  - A support member x3: 13.42 s [13.42 s – 13.43 s]
  - A support non-member: 7.7 ms [7.7 ms – 7.7 ms]
  - A support duplicate: 0.8 ms [0.7 ms – 0.8 ms]
  - M #35 pool block 13 tx: 13.55 s [13.54 s – 13.55 s]
  - M #36 pool block FR13: 13.54 s [13.54 s – 13.54 s]
  - A restart genesis-anchored 12: 3.8 min [1.1 min – 6.5 min]
- bls-min-pk: one main run (BLS: the signature dominates every call; the transaction series give n = 80 / 12 per class).

## Linearity against the counted verifications (AC6)

The model of a restart is `blocks × base + signatures × sig + aggregates × evidence check`. The counted
verifications (`counts.tsv`) over-count: the counters fire before a key lookup that may return early in the
pre-seed zone; the real count comes from the signature-bound BLS restart. The W16 / W8 ratio of the model is
compared with the measured ones; the restart is linear in verifications, not in blocks.

- schnorr: counted verifications W8 15 + 1 aggregate, W16 37 + 1 aggregate; real (from the BLS run) W8 12.0, W16 32.1; model ratio 2.13, measured restart 2.09, FR3 pass 2.21; per-block base W8 41.5 ms, W16 33.9 ms.
- bls-min-sig: counted verifications W8 15 + 1 aggregate, W16 37 + 1 aggregate; real (from the BLS run) W8 12.0, W16 32.1; model ratio 2.50, measured restart 2.50, FR3 pass 2.70; per-block base W8 -0.0 ms, W16 0.0 ms.
- bls-min-pk: counted verifications W8 15 + 1 aggregate, W16 37 + 1 aggregate; real (from the BLS run) W8 12.0, W16 32.1; model ratio 2.51, measured restart 2.51, FR3 pass 2.72; per-block base W8 -8.2 ms, W16 -9.4 ms.

## Full-size figures (W = 500, H = 50)

| Item | Count model | schnorr | bls-min-sig | bls-min-pk |
|---|---|---:|---:|---:|
| DEC-349 scan, worst case per transaction block | `(W − 1)` reads × read (± 2 SE) | 883.1 ms ± 78.6 ms | 1.12 s ± 158.3 ms | 903.1 ms ± 427.2 ms |
| One approval-evidence check at r_eff = 40 | 3-signer check + 37 × per signer | 15.10 s | 1.5 min | 1.2 min |
| DEC-319 restart, 1 signature per block | 550 × (1 sig + read + base) + 25 aggregates + 25 × W reads | 9.2 min | 2.7 h | 2.7 h |
| DEC-319 restart, 3 signatures per block | 550 × (3 sig + read + base) + 25 aggregates + 25 × W reads | 13.5 min | 6.8 h | 7.0 h |
| DEC-319 restart, 19 signatures per block | 550 × (19 sig + read + base) + 25 aggregates + 25 × W reads | 48.1 min | 39.6 h | 41.6 h |
| Worst-case DEC-349 scans on top of a restart | 550 × (W − 1) reads | 8.1 min | 10.3 min | 8.3 min |
| Below-head walk at depth H | `2H` reads × read | 177.0 ms | 224.7 ms | 181.0 ms |
| Ready-entry recount over W headers | `W` reads × read (upper bound) | 884.9 ms | 1.12 s | 904.9 ms |
| Transaction intake (one signature) | measured | 236.1 ms | 13.41 s | 14.16 s |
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

schnorr: 35612 B, bls-min-sig: 61952 B, bls-min-pk: 64128 B


## Story 12.5 — creation and deadline-registry figures (RP2040)

Medians in ms; spreads are min–max over the repetitions. Source: `<scheme>-creation.log` (`bench.py --variant creation`). The registry rows are term increments over the cheap-refusal root (DEC-531): each names the two states it subtracts; the `MAX_BLOCKS` passes run at the production profile.

The direct-case arming order differs from AC3's list where the code ties terms together: replenishment is armed from the Ready entry while the fill is short, so it is in the base (R0); creation at trigger (b) and grace arm on the same first candidate (R2). Twin-scan candidates are held deviation siblings with no fact block due (R4, R5).

### schnorr

| Figure | ms | How |
|---|---:|---|
| Signing, one `CryptoTrait::sign` (n = 8, spread 162.15–162.63) | 162.22 | direct |
| One accepted transfer at intake (K1, n = 128, spread 217.02–229.42) | 225.33 | direct |
| Creation tick at trigger (a), full pool, 18 included (K1) | 580.87 | direct |
| Same fill short of ID 20, nothing built (K2) | 257.78 | direct |
| Build, sign and admit the own block | 323.09 | K1 − K2 |
| Fill per included candidate (upper bound: K2 / 18; also carries the inversion and the size-check skips of the other 110 pool entries) | 14.32 | K2 / n |
| Tick with nothing due, gate open, empty pool (K3 idle) | 3.21 | direct |
| Creation tick at trigger (b), 2 included (K3) | 246.25 | direct |
| Creation over an idle tick, 2 included | 243.03 | K3 create − K3 idle |
| Per further included candidate, fill + own-block admission (18 against 2 included; K1 also walks a full pool) | 20.91 | (K1 − K3 create) / (18 − 2) |
| Cheap-refusal root, replenishment armed (R0, spread 1.35–1.42) | 1.36 | direct |
| + parent recovery (spread 1.37–1.45) | 0.03 | R1 − R0 |
| + creation + grace (one candidate) (spread 1.53–1.67) | 0.16 | R2 − R1 |
| + pacing release (spread 4.66–4.91) | 3.16 | R3 − R2 |
| + twin scan, first candidate (spread 10.32–10.43) | 5.63 | R4 − R3 |
| + twin scan, second candidate (spread 15.27–15.44) | 4.99 | R5 − R4 |
| Direct case, every co-armable term (R3) over the base | 3.34 | R3 − R0 |
| Run case: replenishment + recovery + grace + evidence (V Q, spread 4.81–5.09) | 4.86 | direct |
| Run case over the direct base | 3.50 | V Q − R0 |
| Deviation creation tick at the grace expiry (V) | 247.48 | direct |
| Support for the own run, accepted (V, median of 2) | 227.83 | direct |
| Approval-evidence emission tick (V) | 343.35 | direct |
| Grace-expiry support arm, m = 3 (G1; `sibling_due` subtracted) | 209.55 | G1 support − G1 sibling_due idle |
| `sibling_due` tick at the same instant (G1) | 44.38 | direct |
| Grace-expiry support arm, m = 1 (G2; `sibling_due` subtracted) | 209.59 | G2 support − G2 sibling_due idle |
| `sibling_due` tick at the same instant (G2) | 44.43 | direct |
| Support arm per subgroup member | -0.02 | slope over m = 1, 3 |
| Support arm at a full subgroup (m = 79, count model) | 208.11 | m_lo arm + (79 − m_lo) × slope |
| Twin scan per candidate (mean of two) | 5.31 | (R5 − R3) / 2 |

- The walk per skipped candidate is not isolated: the inputs give one fill size (K2 walks all 128 entries and applies 18); it is inside the K2 / n bound.
- Twin scan count model: if every active position in `[f − H, f − 1]` held one candidate (a full `H` window), 50 candidates ≈ 265.4 ms per root while the creation gate is open; each further held sibling of a position adds one more.

Core 0 painted high-water: 24688 B

### bls-min-sig

| Figure | ms | How |
|---|---:|---|
| Signing, one `CryptoTrait::sign` (n = 8, spread 2024.46–2025.49) | 2024.65 | direct |
| One accepted transfer at intake (K1, n = 128, spread 13426.37–13431.39) | 13429.50 | direct |
| Creation tick at trigger (a), full pool, 22 included (K1) | 2406.50 | direct |
| Same fill short of ID 20, nothing built (K2) | 258.43 | direct |
| Build, sign and admit the own block | 2148.07 | K1 − K2 |
| Fill per included candidate (upper bound: K2 / 22; also carries the inversion and the size-check skips of the other 106 pool entries) | 11.75 | K2 / n |
| Tick with nothing due, gate open, empty pool (K3 idle) | 2.48 | direct |
| Creation tick at trigger (b), 2 included (K3) | 2097.27 | direct |
| Creation over an idle tick, 2 included | 2094.80 | K3 create − K3 idle |
| Per further included candidate, fill + own-block admission (22 against 2 included; K1 also walks a full pool) | 15.46 | (K1 − K3 create) / (22 − 2) |
| Cheap-refusal root, replenishment armed (R0, spread 1.10–1.19) | 1.11 | direct |
| + parent recovery (spread 1.11–1.20) | 0.01 | R1 − R0 |
| + creation + grace (one candidate) (spread 1.31–1.44) | 0.20 | R2 − R1 |
| + pacing release (spread 4.33–4.47) | 3.05 | R3 − R2 |
| + twin scan, first candidate (spread 10.19–10.38) | 5.87 | R4 − R3 |
| + twin scan, second candidate (spread 15.80–15.93) | 5.58 | R5 − R4 |
| Direct case, every co-armable term (R3) over the base | 3.26 | R3 − R0 |
| Run case: replenishment + recovery + grace + evidence (V Q, spread 4.77–5.01) | 4.81 | direct |
| Run case over the direct base | 3.69 | V Q − R0 |
| Deviation creation tick at the grace expiry (V) | 2100.34 | direct |
| Support for the own run, accepted (V, median of 2) | 13432.31 | direct |
| Approval-evidence emission tick (V) | 4088.87 | direct |
| Grace-expiry support arm, m = 3 (G1; `sibling_due` subtracted) | 2049.31 | G1 support − G1 sibling_due idle |
| `sibling_due` tick at the same instant (G1) | 20.42 | direct |
| Grace-expiry support arm, m = 1 (G2; `sibling_due` subtracted) | 2049.06 | G2 support − G2 sibling_due idle |
| `sibling_due` tick at the same instant (G2) | 20.53 | direct |
| Support arm per subgroup member | 0.13 | slope over m = 1, 3 |
| Support arm at a full subgroup (m = 79, count model) | 2058.93 | m_lo arm + (79 − m_lo) × slope |
| Twin scan per candidate (mean of two) | 5.72 | (R5 − R3) / 2 |

- The walk per skipped candidate is not isolated: the inputs give one fill size (K2 walks all 128 entries and applies 22); it is inside the K2 / n bound.
- Twin scan count model: if every active position in `[f − H, f − 1]` held one candidate (a full `H` window), 50 candidates ≈ 286.1 ms per root while the creation gate is open; each further held sibling of a position adds one more.

Core 0 painted high-water: 36792 B

### bls-min-pk

| Figure | ms | How |
|---|---:|---|
| Signing, one `CryptoTrait::sign` (n = 8, spread 4204.45–4205.66) | 4204.90 | direct |
| One accepted transfer at intake (K1, n = 128, spread 14953.39–14958.22) | 14956.03 | direct |
| Creation tick at trigger (a), full pool, 13 included (K1) | 4553.41 | direct |
| Same fill short of ID 20, nothing built (K2) | 252.04 | direct |
| Build, sign and admit the own block | 4301.37 | K1 − K2 |
| Fill per included candidate (upper bound: K2 / 13; also carries the inversion and the size-check skips of the other 115 pool entries) | 19.39 | K2 / n |
| Tick with nothing due, gate open, empty pool (K3 idle) | 2.41 | direct |
| Creation tick at trigger (b), 2 included (K3) | 4276.56 | direct |
| Creation over an idle tick, 2 included | 4274.15 | K3 create − K3 idle |
| Per further included candidate, fill + own-block admission (13 against 2 included; K1 also walks a full pool) | 25.17 | (K1 − K3 create) / (13 − 2) |
| Cheap-refusal root, replenishment armed (R0, spread 1.10–1.18) | 1.12 | direct |
| + parent recovery (spread 1.11–1.21) | -0.00 | R1 − R0 |
| + creation + grace (one candidate) (spread 1.29–1.41) | 0.18 | R2 − R1 |
| + pacing release (spread 4.33–4.51) | 3.06 | R3 − R2 |
| + twin scan, first candidate (spread 9.92–10.03) | 5.58 | R4 − R3 |
| + twin scan, second candidate (spread 14.98–15.07) | 5.12 | R5 − R4 |
| Direct case, every co-armable term (R3) over the base | 3.24 | R3 − R0 |
| Run case: replenishment + recovery + grace + evidence (V Q, spread 4.77–5.06) | 4.80 | direct |
| Run case over the direct base | 3.68 | V Q − R0 |
| Deviation creation tick at the grace expiry (V) | 4278.58 | direct |
| Support for the own run, accepted (V, median of 2) | 14957.91 | direct |
| Approval-evidence emission tick (V) | 7538.67 | direct |
| Grace-expiry support arm, m = 3 (G1; `sibling_due` subtracted) | 4228.54 | G1 support − G1 sibling_due idle |
| `sibling_due` tick at the same instant (G1) | 19.78 | direct |
| Grace-expiry support arm, m = 1 (G2; `sibling_due` subtracted) | 4227.90 | G2 support − G2 sibling_due idle |
| `sibling_due` tick at the same instant (G2) | 19.91 | direct |
| Support arm per subgroup member | 0.32 | slope over m = 1, 3 |
| Support arm at a full subgroup (m = 79, count model) | 4252.78 | m_lo arm + (79 − m_lo) × slope |
| Twin scan per candidate (mean of two) | 5.35 | (R5 − R3) / 2 |

- The walk per skipped candidate is not isolated: the inputs give one fill size (K2 walks all 128 entries and applies 13); it is inside the K2 / n bound.
- Twin scan count model: if every active position in `[f − H, f − 1]` held one candidate (a full `H` window), 50 candidates ≈ 267.4 ms per root while the creation gate is open; each further held sibling of a position adds one more.

Core 0 painted high-water: 54648 B
