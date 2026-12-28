# RP2040 timing bench — schnorr-evidence-s115

Source log: `schnorr-evidence-s115.log`. Times in µs (1 µs embassy timer).

Node-seed derivation (8 runs): min 428, median 449.5, max 1350

Signing, one `CryptoTrait::sign` (8 runs): min 161991, median 162082.0, max 162588

Core 0 painted high-water: 21652 B

Answers against the replay on the computer: 72 on the board, 0 differ or are missing.


Head line on the console, room in the queue: median 89.0 µs (max 160); full queue: median 9 µs, 38 of 61 lines lost.

- lost lines are counted: yes
- a notice stands before a line and has its level: yes
- a long line is cut and ended: yes

| Phase | Kind | n | outcomes | min | median | max | records |
|---|---|---:|---|---:|---:|---:|---|
| E3 erase | erase | 1 | 1 | 256928 | 256928 | 256928 | 2..2 |
| E3 #1 collecting | block | 1 | 2 | 281761 | 281761 | 281761 | 4..4 |
| E3 #0 genesis pass | block | 1 | 2 | 1377890 | 1377890 | 1377890 | 6..6 |
| E3 #2 tx | block | 1 | 2 | 2737305 | 2737305 | 2737305 | 8..8 |
| E3 #3 tx | block | 1 | 2 | 519078 | 519078 | 519078 | 10..10 |
| E3 #4 tx | block | 1 | 2 | 966165 | 966165 | 966165 | 12..12 |
| E3 #5 tx | block | 1 | 2 | 757703 | 757703 | 757703 | 14..14 |
| E3 #6 tx | block | 1 | 2 | 750682 | 750682 | 750682 | 16..16 |
| E3 #7 tx | block | 1 | 2 | 1187477 | 1187477 | 1187477 | 18..18 |
| E3 #8 balance | block | 1 | 2 | 297507 | 297507 | 297507 | 20..20 |
| E3 #9 config | block | 1 | 2 | 515562 | 515562 | 515562 | 22..22 |
| E3 #10 tx | block | 1 | 2 | 526243 | 526243 | 526243 | 24..24 |
| E3 #11 tx | block | 1 | 2 | 527607 | 527607 | 527607 | 26..26 |
| E3 #12 tx | block | 1 | 2 | 751090 | 751090 | 751090 | 28..28 |
| E3 #13 deviation | block | 1 | 2 | 532565 | 532565 | 532565 | 30..30 |
| E3 #14 evidence signers=3 | block | 1 | 2 | 1557867 | 1557867 | 1557867 | 32..32 |
| reads | state | 1 | 0 | 1147 | 1147 | 1147 | 52..52 |
| reads | balance | 7 | 0 | 835 | 1866 | 2079 | 34..40 |
| reads | utxos | 1 | 0 | 1950 | 1950 | 1950 | 51..51 |
| reads | by hash | 1 | 0 | 11169 | 11169 | 11169 | 50..50 |
| reads | by sequence | 9 | 0 | 943 | 11212 | 11460 | 41..49 |
| E4 erase | erase | 1 | 1 | 256955 | 256955 | 256955 | 54..54 |
| E4 #1 collecting | block | 1 | 2 | 278256 | 278256 | 278256 | 56..56 |
| E4 #0 genesis pass | block | 1 | 2 | 1386497 | 1386497 | 1386497 | 58..58 |
| E4 #2 tx | block | 1 | 2 | 2737232 | 2737232 | 2737232 | 60..60 |
| E4 #3 tx | block | 1 | 2 | 526819 | 526819 | 526819 | 62..62 |
| E4 #4 tx | block | 1 | 2 | 1189264 | 1189264 | 1189264 | 64..64 |
| E4 #5 tx | block | 1 | 2 | 526884 | 526884 | 526884 | 66..66 |
| E4 #6 tx | block | 1 | 2 | 518606 | 518606 | 518606 | 68..68 |
| E4 #7 tx | block | 1 | 2 | 525010 | 525010 | 525010 | 70..70 |
| E4 #8 balance | block | 1 | 2 | 295746 | 295746 | 295746 | 72..72 |
| E4 #9 config | block | 1 | 2 | 517450 | 517450 | 517450 | 74..74 |
| E4 #10 tx | block | 1 | 2 | 524382 | 524382 | 524382 | 76..76 |
| E4 #11 tx | block | 1 | 2 | 526625 | 526625 | 526625 | 78..78 |
| E4 #12 tx | block | 1 | 2 | 522809 | 522809 | 522809 | 80..80 |
| E4 #13 deviation | block | 1 | 2 | 526288 | 526288 | 526288 | 82..82 |
| E4 #14 evidence signers=4 | block | 1 | 2 | 1909273 | 1909273 | 1909273 | 84..84 |
| reads | state | 1 | 0 | 1175 | 1175 | 1175 | 106..106 |
| reads | balance | 9 | 0 | 816 | 1857 | 2100 | 86..94 |
| reads | utxos | 1 | 0 | 1946 | 1946 | 1946 | 105..105 |
| reads | by hash | 1 | 0 | 11158 | 11158 | 11158 | 104..104 |
| reads | by sequence | 9 | 0 | 939 | 11212 | 11510 | 95..103 |

Per-record times are in the log (`R <idx> <kind> <expect> <got> us=<t>`).
