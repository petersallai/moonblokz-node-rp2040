# RP2040 timing bench — schnorr-evidence-s115r

Source log: `schnorr-evidence-s115r.log`. Times in µs (1 µs embassy timer).

Node-seed derivation (8 runs): min 474, median 495.5, max 1358

Signing, one `CryptoTrait::sign` (8 runs): min 187348, median 187438.5, max 187811

Core 0 painted high-water: 21692 B

Answers against the replay on the computer: 72 on the board, 0 differ or are missing.


What the script saw:

- /LT: as it says
- /LD: as it says
- /LI: as it says
- /LW: as it says
- /LE: as it says
- /LO: as it says
- /LI: as it says
- /LM bench,W: as it says
- /LM bench,-: as it says
- closed for 10 s: lost lines counted: 141
- run passed

Head line on the console, room in the queue: median 184.5 µs (max 245); full queue: not measured, 1 of 96 lines lost.

- lost lines are counted: yes
- a notice stands before a line and has its level: yes
- a long line is cut and ended: yes

| Phase | Kind | n | outcomes | min | median | max | records |
|---|---|---:|---|---:|---:|---:|---|
| E3 erase | erase | 1 | 1 | 256890 | 256890 | 256890 | 2..2 |
| E3 #1 collecting | block | 1 | 2 | 318430 | 318430 | 318430 | 4..4 |
| E3 #0 genesis pass | block | 1 | 2 | 1573690 | 1573690 | 1573690 | 6..6 |
| E3 #2 tx | block | 1 | 2 | 3175156 | 3175156 | 3175156 | 8..8 |
| E3 #3 tx | block | 1 | 2 | 593326 | 593326 | 593326 | 10..10 |
| E3 #4 tx | block | 1 | 2 | 1113552 | 1113552 | 1113552 | 12..12 |
| E3 #5 tx | block | 1 | 2 | 872933 | 872933 | 872933 | 14..14 |
| E3 #6 tx | block | 1 | 2 | 863985 | 863985 | 863985 | 16..16 |
| E3 #7 tx | block | 1 | 2 | 1370829 | 1370829 | 1370829 | 18..18 |
| E3 #8 balance | block | 1 | 2 | 339124 | 339124 | 339124 | 20..20 |
| E3 #9 config | block | 1 | 2 | 592540 | 592540 | 592540 | 22..22 |
| E3 #10 tx | block | 1 | 2 | 606276 | 606276 | 606276 | 24..24 |
| E3 #11 tx | block | 1 | 2 | 608518 | 608518 | 608518 | 26..26 |
| E3 #12 tx | block | 1 | 2 | 867121 | 867121 | 867121 | 28..28 |
| E3 #13 deviation | block | 1 | 2 | 607570 | 607570 | 607570 | 30..30 |
| E3 #14 evidence signers=3 | block | 1 | 2 | 1790591 | 1790591 | 1790591 | 32..32 |
| reads | state | 1 | 2 | 264 | 264 | 264 | 52..52 |
| reads | balance | 7 | 1,2 | 14 | 15 | 21 | 34..40 |
| reads | utxos | 1 | 1 | 56 | 56 | 56 | 51..51 |
| reads | by hash | 1 | 1 | 4315 | 4315 | 4315 | 50..50 |
| reads | by sequence | 9 | 1,2 | 74 | 4473 | 4529 | 41..49 |
| E4 erase | erase | 1 | 1 | 256947 | 256947 | 256947 | 54..54 |
| E4 #1 collecting | block | 1 | 2 | 317710 | 317710 | 317710 | 56..56 |
| E4 #0 genesis pass | block | 1 | 2 | 1575747 | 1575747 | 1575747 | 58..58 |
| E4 #2 tx | block | 1 | 2 | 3172161 | 3172161 | 3172161 | 60..60 |
| E4 #3 tx | block | 1 | 2 | 600346 | 600346 | 600346 | 62..62 |
| E4 #4 tx | block | 1 | 2 | 1375771 | 1375771 | 1375771 | 64..64 |
| E4 #5 tx | block | 1 | 2 | 603058 | 603058 | 603058 | 66..66 |
| E4 #6 tx | block | 1 | 2 | 593776 | 593776 | 593776 | 68..68 |
| E4 #7 tx | block | 1 | 2 | 603159 | 603159 | 603159 | 70..70 |
| E4 #8 balance | block | 1 | 2 | 337605 | 337605 | 337605 | 72..72 |
| E4 #9 config | block | 1 | 2 | 590956 | 590956 | 590956 | 74..74 |
| E4 #10 tx | block | 1 | 2 | 603999 | 603999 | 603999 | 76..76 |
| E4 #11 tx | block | 1 | 2 | 604288 | 604288 | 604288 | 78..78 |
| E4 #12 tx | block | 1 | 2 | 601764 | 601764 | 601764 | 80..80 |
| E4 #13 deviation | block | 1 | 2 | 603935 | 603935 | 603935 | 82..82 |
| E4 #14 evidence signers=4 | block | 1 | 2 | 2191030 | 2191030 | 2191030 | 84..84 |
| reads | state | 1 | 2 | 263 | 263 | 263 | 106..106 |
| reads | balance | 9 | 1,2 | 14 | 15 | 20 | 86..94 |
| reads | utxos | 1 | 1 | 56 | 56 | 56 | 105..105 |
| reads | by hash | 1 | 1 | 4316 | 4316 | 4316 | 104..104 |
| reads | by sequence | 9 | 1,2 | 74 | 4475 | 4565 | 95..103 |

Per-record times are in the log (`R <idx> <kind> <expect> <got> us=<t>`).
