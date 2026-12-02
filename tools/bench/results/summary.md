# Story 12.3 — RP2040 unit times and full-size figures

Derived by `tools/bench/analyze.py` from the bench logs (DEC-414..416). Times are medians;
"by difference" names the two measurements it subtracts. Full-size figures are count models at
the default `W = 500`, `H = 50` on the production profile.

## Unit times

| Unit | How | schnorr | bls-min-sig | bls-min-pk |
|---|---|---:|---:|---:|
| Signature verification | tx accepted (anchor h) − tx refused before any signature (anchor below window) | 235.9 ms | 13.42 s | 14.16 s |
| Transaction intake, accepted | median of 80 | 236.1 ms | 13.42 s | 14.16 s |
| Block read + parse (DEC-349 scan) | slope of n = 1 head extensions vs scan reads, W8 and W16 points | 2.1 ms | 2.4 ms | 2.3 ms |
| — W8 points only | slope, S series | 2.7 ms | 2.5 ms | 2.1 ms |
| — W16 points | slope, T series (+ the W8 r = 4 point) | 1.9 ms | 2.2 ms | 2.1 ms |
| Head extension, 1 transfer, 0 reads | intercept of the same fit | 547.7 ms | 26.90 s | 28.39 s |
| Each further transfer in a block | (max-transfer block − 1-transfer block at the same reads) / (n − 1) | 238.0 ms | 13.42 s | 14.16 s |
| Balance block (creator signature only) | A #8 | 306.0 ms | 13.48 s | 14.22 s |
| Approval evidence check (3 of m = 4 signers) | A #14 evidence − A #8 balance block | 1.26 s | 17.60 s | 17.30 s |
| Support, subgroup member | below-head walk + ranking + signature | 243.8 ms | 13.43 s | 14.17 s |
| Support, non-member | walk + ranking, no signature | 7.6 ms | 7.7 ms | 8.0 ms |
| Support, duplicate | dedupe hit | 0.8 ms | 0.8 ms | 0.8 ms |
| Pool block, 13 verified transfers | FR32 removal + expiry, FR15 over 36 Deferred, verified-bit skip | 401.5 ms | 13.55 s | 14.30 s |
| Pool block with an FR13 addendum | FR13 selection over the pool | 384.0 ms | 13.54 s | 14.29 s |
| Collecting-phase block (stored) | B #5 | 56.7 ms | 56.7 ms | 56.7 ms |
| FR3 pass, W8 segment (12 blocks) | B #16, the block that completes acquisition | 4.29 s | 2.8 min | 2.9 min |
| FR3 pass, W16 segment (24 blocks) | C #33 | 9.50 s | 7.5 min | 7.8 min |
| Restart, genesis-anchored, 12 blocks | A | 7.33 s | 6.5 min | 6.9 min |
| Restart, window-anchored W8, 12 blocks | B (one evidence aggregate) | 4.60 s | 3.0 min | 3.1 min |
| Restart, window-anchored W16, 24 blocks | C (one evidence aggregate) | 9.64 s | 7.5 min | 7.8 min |

## Linearity (AC6)

- schnorr: W16 / W8 restart = 2.10 (blocks 24 / 12 = 2.00); FR3 pass W16 / W8 = 2.22.
- schnorr: per-read slope W8 2.71 ms, W16 1.94 ms.
- bls-min-sig: W16 / W8 restart = 2.50 (blocks 24 / 12 = 2.00); FR3 pass W16 / W8 = 2.70.
- bls-min-sig: per-read slope W8 2.54 ms, W16 2.25 ms.
- bls-min-pk: W16 / W8 restart = 2.51 (blocks 24 / 12 = 2.00); FR3 pass W16 / W8 = 2.72.
- bls-min-pk: per-read slope W8 2.14 ms, W16 2.14 ms.

## Full-size figures (W = 500, H = 50)

| Item | Count model | schnorr | bls-min-sig | bls-min-pk |
|---|---|---:|---:|---:|
| DEC-349 scan, worst case per transaction block | `(W − 1)` reads × read | 1.07 s | 1.19 s | 1.14 s |
| DEC-319 restart, 1 signature per block | 550 × (1 sig + read) + 25 aggregates | 6.1 min | 2.2 h | 2.3 h |
| DEC-319 restart, 3 signatures per block | 550 × (3 sig + read) + 25 aggregates | 10.4 min | 6.3 h | 6.6 h |
| DEC-319 restart, 19 signatures per block | 550 × (19 sig + read) + 25 aggregates | 45.0 min | 39.1 h | 41.2 h |
| Restart, measured per-block rate × 550 | W8 restart / 12 × 550 (this fixture mix) | 3.5 min | 2.3 h | 2.4 h |
| Below-head walk at depth H | `2H` reads × read | 213.6 ms | 238.4 ms | 228.3 ms |
| Ready-entry recount over W headers | `W` reads × read (upper bound; the walk reuses the active-set reads) | 1.07 s | 1.19 s | 1.14 s |
| Transaction intake (one signature) | measured | 236.1 ms | 13.42 s | 14.16 s |
| Full pool re-verification after a switch (DEC-375) | 128 × sig | 30.20 s | 28.6 min | 30.2 min |

The 25 aggregates (DEC-396: at most `floor(H/2)` evidence blocks in a restart's top `H`) cost
`r_eff = 40` verifications each under Schnorr, and one pairing check each under BLS, taken as the
measured approval-evidence check (A #14 − A #8, 3 signers); a BLS aggregate's per-signer cost is
a point addition, small next to the pairing.
