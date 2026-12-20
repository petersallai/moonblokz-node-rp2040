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


## Story 12.5 — creation and deadline-registry figures (RP2040)

Medians in ms; spreads are min–max over the repetitions. Source: `<scheme>-creation.log` (`bench.py --variant creation`). The registry rows are term increments over the cheap-refusal root (DEC-531): each names the two states it subtracts; the `MAX_BLOCKS` passes run at the production profile.

The direct-case arming order differs from AC3's list where the code ties terms together: replenishment is armed from the Ready entry while the fill is short, so it is in the base (R0); creation at trigger (b) and grace arm on the same first candidate (R2). Twin-scan candidates are held deviation siblings with no fact block due (R4, R5).

### schnorr

| Figure | ms | How |
|---|---:|---|
| Signing, one `CryptoTrait::sign` (n = 8, spread 160.76–161.29) | 160.81 | direct |
| One accepted transfer at intake (K1, n = 128, spread 216.97–229.47) | 225.28 | direct |
| Creation tick at trigger (a), full pool, 18 included (K1) | 580.21 | direct |
| Same fill short of ID 20, nothing built (K2) | 257.26 | direct |
| Build, sign and admit the own block | 322.94 | K1 − K2 |
| Fill per included candidate (upper bound: K2 / 18; also carries the inversion and the size-check skips of the other 110 pool entries) | 14.29 | K2 / n |
| Walk per skipped candidate (128 against 20 pool entries, 18 included in both; each visit also runs `top_after`'s ranked scan) | 2.11 | (K2 − K2b) / 108 |
| Tick with nothing due, gate open, empty pool (K3 idle) | 3.24 | direct |
| Creation tick at trigger (b), 2 included (K3) | 244.99 | direct |
| Creation over an idle tick, 2 included | 241.76 | K3 create − K3 idle |
| Per further included candidate, fill + own-block admission (18 against 2 included; K1 also walks a full pool) | 20.95 | (K1 − K3 create) / (18 − 2) |
| Cheap-refusal root, replenishment armed (R0, spread 1.35–1.43) | 1.36 | direct |
| + parent recovery (spread 1.37–1.47) | 0.02 | R1 − R0 |
| + creation + grace (one candidate) (spread 1.53–1.69) | 0.17 | R2 − R1 |
| + pacing release (spread 4.69–4.92) | 3.17 | R3 − R2 |
| + twin scan, first candidate (spread 10.28–10.40) | 5.61 | R4 − R3 |
| + twin scan, second candidate (spread 15.31–15.44) | 5.02 | R5 − R4 |
| Direct case, every co-armable term (R3) over the base | 3.36 | R3 − R0 |
| … with two deviation-sibling candidates (R5) over the base | 14.00 | R5 − R0 |
| Run case: replenishment + recovery + grace + evidence (V Q, spread 4.85–5.11; release cannot co-exist: inside the own run a child of the run block is invalid, DEC-484) | 4.87 | direct |
| Run case over the direct base | 3.51 | V Q − R0 |
| Deviation creation tick at the grace expiry (V) | 246.10 | direct |
| Support for the own run, accepted (V, median of 2) | 227.73 | direct |
| Approval-evidence emission tick (V) | 339.73 | direct |
| Grace-expiry support arm, m = 3 (G1; `sibling_due` subtracted) | 207.81 | G1 support − G1 sibling_due idle |
| `sibling_due` tick at the same instant (G1) | 44.13 | direct |
| Grace-expiry support arm, m = 1 (G2; `sibling_due` subtracted) | 207.81 | G2 support − G2 sibling_due idle |
| `sibling_due` tick at the same instant (G2) | 44.23 | direct |
| Support arm per subgroup member: not measurable, upper bound | 0.27 | arm(m = 3) − arm(m = 1) = +0.00 ms, within the signing spread 0.53 ms; spread / (3 − 1) |
| Support arm at a full subgroup (m = 79), upper bound | 228.11 | m = 3 arm + (79 − 3) × bound |
| Twin scan per deviation-sibling candidate (another creator; mean of two) | 5.32 | (R5 − R3) / 2 |
| Twin-world base: replenishment, creation, grace (R6, spread 1.52–1.65) | 1.53 | direct |
| + one real twin, fact block at d = 1 (spread 9.90–10.02) | 8.41 | R7 − R6 |
| + a second real twin, fact block at d = 7 (spread 18.29–18.39) | 8.39 | R8 − R7 |
| Real-twin walk per entry: not measurable, upper bound | 0.02 | difference -0.02 ms, Q spread 0.13 ms; the larger / 6 |
| One real twin at full size (`ancestor_at` ≤ H = 50, `fact_unique` ≤ W = 500 entries) | 14.53 | (R7 − R6) + per-entry × ((H + W) / 2 − 1) |

- Twin scan count model: if every active position in `[f − H, f − 1]` held one deviation-sibling candidate (a full `H` window), 50 candidates ≈ 265.8 ms per scan while the creation gate is open; each further held sibling of a position adds one more.
- Real-twin count model: one scan pays per real twin its two header reads, one fact-block read and a walk of up to H + W entries (14.5 ms at full size); 50 real twins ≈ 726 ms per scan. The scan runs once per settled root (`creation_instant`), twice when grace is unarmed and the fill is empty (`fact_due_direct`), and once more in a tick (`create_own_block`).

Core 0 painted high-water: 24688 B

### bls-min-sig

| Figure | ms | How |
|---|---:|---|
| Signing, one `CryptoTrait::sign` (n = 8, spread 2023.63–2025.16) | 2024.36 | direct |
| One accepted transfer at intake (K1, n = 128, spread 13425.70–13431.05) | 13428.54 | direct |
| Creation tick at trigger (a), full pool, 22 included (K1) | 2400.85 | direct |
| Same fill short of ID 20, nothing built (K2) | 258.03 | direct |
| Build, sign and admit the own block | 2142.82 | K1 − K2 |
| Fill per included candidate (upper bound: K2 / 22; also carries the inversion and the size-check skips of the other 106 pool entries) | 11.73 | K2 / n |
| Walk per skipped candidate (128 against 24 pool entries, 22 included in both; each visit also runs `top_after`'s ranked scan) | 2.17 | (K2 − K2b) / 104 |
| Tick with nothing due, gate open, empty pool (K3 idle) | 2.46 | direct |
| Creation tick at trigger (b), 2 included (K3) | 2095.12 | direct |
| Creation over an idle tick, 2 included | 2092.66 | K3 create − K3 idle |
| Per further included candidate, fill + own-block admission (22 against 2 included; K1 also walks a full pool) | 15.29 | (K1 − K3 create) / (22 − 2) |
| Cheap-refusal root, replenishment armed (R0, spread 1.09–1.18) | 1.10 | direct |
| + parent recovery (spread 1.09–1.18) | 0.01 | R1 − R0 |
| + creation + grace (one candidate) (spread 1.28–1.40) | 0.20 | R2 − R1 |
| + pacing release (spread 4.34–4.52) | 3.08 | R3 − R2 |
| + twin scan, first candidate (spread 10.16–10.30) | 5.81 | R4 − R3 |
| + twin scan, second candidate (spread 15.66–15.79) | 5.51 | R5 − R4 |
| Direct case, every co-armable term (R3) over the base | 3.28 | R3 − R0 |
| … with two deviation-sibling candidates (R5) over the base | 14.61 | R5 − R0 |
| Run case: replenishment + recovery + grace + evidence (V Q, spread 4.76–4.98; release cannot co-exist: inside the own run a child of the run block is invalid, DEC-484) | 4.80 | direct |
| Run case over the direct base | 3.70 | V Q − R0 |
| Deviation creation tick at the grace expiry (V) | 2101.10 | direct |
| Support for the own run, accepted (V, median of 2) | 13430.72 | direct |
| Approval-evidence emission tick (V) | 4086.08 | direct |
| Grace-expiry support arm, m = 3 (G1; `sibling_due` subtracted) | 2049.19 | G1 support − G1 sibling_due idle |
| `sibling_due` tick at the same instant (G1) | 20.43 | direct |
| Grace-expiry support arm, m = 1 (G2; `sibling_due` subtracted) | 2048.74 | G2 support − G2 sibling_due idle |
| `sibling_due` tick at the same instant (G2) | 20.56 | direct |
| Support arm per subgroup member: not measurable, upper bound | 0.77 | arm(m = 3) − arm(m = 1) = +0.45 ms, within the signing spread 1.53 ms; spread / (3 − 1) |
| Support arm at a full subgroup (m = 79), upper bound | 2107.33 | m = 3 arm + (79 − 3) × bound |
| Twin scan per deviation-sibling candidate (another creator; mean of two) | 5.66 | (R5 − R3) / 2 |
| Twin-world base: replenishment, creation, grace (R6, spread 1.29–1.43) | 1.30 | direct |
| + one real twin, fact block at d = 1 (spread 9.82–9.96) | 8.61 | R7 − R6 |
| + a second real twin, fact block at d = 7 (spread 18.14–18.28) | 8.30 | R8 − R7 |
| Real-twin walk per entry: not measurable, upper bound | 0.05 | difference -0.32 ms, Q spread 0.14 ms; the larger / 6 |
| One real twin at full size (`ancestor_at` ≤ H = 50, `fact_unique` ≤ W = 500 entries) | 23.16 | (R7 − R6) + per-entry × ((H + W) / 2 − 1) |

- Twin scan count model: if every active position in `[f − H, f − 1]` held one deviation-sibling candidate (a full `H` window), 50 candidates ≈ 283.1 ms per scan while the creation gate is open; each further held sibling of a position adds one more.
- Real-twin count model: one scan pays per real twin its two header reads, one fact-block read and a walk of up to H + W entries (23.2 ms at full size); 50 real twins ≈ 1158 ms per scan. The scan runs once per settled root (`creation_instant`), twice when grace is unarmed and the fill is empty (`fact_due_direct`), and once more in a tick (`create_own_block`).

Core 0 painted high-water: 36800 B

### bls-min-pk

| Figure | ms | How |
|---|---:|---|
| Signing, one `CryptoTrait::sign` (n = 8, spread 4203.80–4205.15) | 4204.80 | direct |
| One accepted transfer at intake (K1, n = 128, spread 14953.28–14958.53) | 14955.87 | direct |
| Creation tick at trigger (a), full pool, 13 included (K1) | 4555.47 | direct |
| Same fill short of ID 20, nothing built (K2) | 251.11 | direct |
| Build, sign and admit the own block | 4304.36 | K1 − K2 |
| Fill per included candidate (upper bound: K2 / 13; also carries the inversion and the size-check skips of the other 115 pool entries) | 19.32 | K2 / n |
| Walk per skipped candidate (128 against 16 pool entries, 13 included in both; each visit also runs `top_after`'s ranked scan) | 2.05 | (K2 − K2b) / 112 |
| Tick with nothing due, gate open, empty pool (K3 idle) | 2.40 | direct |
| Creation tick at trigger (b), 2 included (K3) | 4275.53 | direct |
| Creation over an idle tick, 2 included | 4273.13 | K3 create − K3 idle |
| Per further included candidate, fill + own-block admission (13 against 2 included; K1 also walks a full pool) | 25.45 | (K1 − K3 create) / (13 − 2) |
| Cheap-refusal root, replenishment armed (R0, spread 1.10–1.20) | 1.10 | direct |
| + parent recovery (spread 1.10–1.20) | 0.01 | R1 − R0 |
| + creation + grace (one candidate) (spread 1.29–1.41) | 0.19 | R2 − R1 |
| + pacing release (spread 4.33–4.53) | 3.06 | R3 − R2 |
| + twin scan, first candidate (spread 9.90–10.04) | 5.58 | R4 − R3 |
| + twin scan, second candidate (spread 15.02–15.12) | 5.12 | R5 − R4 |
| Direct case, every co-armable term (R3) over the base | 3.26 | R3 − R0 |
| … with two deviation-sibling candidates (R5) over the base | 13.96 | R5 − R0 |
| Run case: replenishment + recovery + grace + evidence (V Q, spread 4.78–5.07; release cannot co-exist: inside the own run a child of the run block is invalid, DEC-484) | 4.82 | direct |
| Run case over the direct base | 3.71 | V Q − R0 |
| Deviation creation tick at the grace expiry (V) | 4281.16 | direct |
| Support for the own run, accepted (V, median of 2) | 14958.91 | direct |
| Approval-evidence emission tick (V) | 7535.91 | direct |
| Grace-expiry support arm, m = 3 (G1; `sibling_due` subtracted) | 4228.11 | G1 support − G1 sibling_due idle |
| `sibling_due` tick at the same instant (G1) | 19.70 | direct |
| Grace-expiry support arm, m = 1 (G2; `sibling_due` subtracted) | 4228.55 | G2 support − G2 sibling_due idle |
| `sibling_due` tick at the same instant (G2) | 19.88 | direct |
| Support arm per subgroup member: not measurable, upper bound | 0.68 | arm(m = 3) − arm(m = 1) = -0.43 ms, within the signing spread 1.36 ms; spread / (3 − 1) |
| Support arm at a full subgroup (m = 79), upper bound | 4279.64 | m = 3 arm + (79 − 3) × bound |
| Twin scan per deviation-sibling candidate (another creator; mean of two) | 5.35 | (R5 − R3) / 2 |
| Twin-world base: replenishment, creation, grace (R6, spread 1.28–1.41) | 1.29 | direct |
| + one real twin, fact block at d = 1 (spread 9.62–9.72) | 8.36 | R7 − R6 |
| + a second real twin, fact block at d = 7 (spread 18.12–18.24) | 8.56 | R8 − R7 |
| Real-twin walk per entry (one `ancestor_at` and one `fact_unique` step) | 0.03 | ((R8 − R7) − (R7 − R6)) / 6 |
| One real twin at full size (`ancestor_at` ≤ H = 50, `fact_unique` ≤ W = 500 entries) | 17.40 | (R7 − R6) + per-entry × ((H + W) / 2 − 1) |

- Twin scan count model: if every active position in `[f − H, f − 1]` held one deviation-sibling candidate (a full `H` window), 50 candidates ≈ 267.5 ms per scan while the creation gate is open; each further held sibling of a position adds one more.
- Real-twin count model: one scan pays per real twin its two header reads, one fact-block read and a walk of up to H + W entries (17.4 ms at full size); 50 real twins ≈ 870 ms per scan. The scan runs once per settled root (`creation_instant`), twice when grace is unarmed and the fill is empty (`fact_due_direct`), and once more in a tick (`create_own_block`).

Core 0 painted high-water: 54648 B
