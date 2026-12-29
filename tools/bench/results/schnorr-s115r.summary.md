# RP2040 timing bench — schnorr-s115r

Source log: `schnorr-s115r.log`. Times in µs (1 µs embassy timer).

Node-seed derivation (8 runs): min 416, median 433.0, max 1344

Signing, one `CryptoTrait::sign` (8 runs): min 186505, median 186657.5, max 187197

Core 0 painted high-water: 26628 B

Answers against the replay on the computer: 375 on the board, 0 differ or are missing.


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

Head line on the console, room in the queue: median 183.0 µs (max 254); full queue: not measured, 1 of 110 lines lost.

- lost lines are counted: yes
- a notice stands before a line and has its level: yes
- a long line is cut and ended: yes

| Phase | Kind | n | outcomes | min | median | max | records |
|---|---|---:|---|---:|---:|---:|---|
| A erase | erase | 1 | 1 | 257030 | 257030 | 257030 | 2..2 |
| A #1 collecting | block | 1 | 2 | 316708 | 316708 | 316708 | 4..4 |
| A #0 genesis pass | block | 1 | 2 | 1562528 | 1562528 | 1562528 | 6..6 |
| A #2 tx | block | 1 | 2 | 3169196 | 3169196 | 3169196 | 8..8 |
| A #3 tx | block | 1 | 2 | 590890 | 590890 | 590890 | 10..10 |
| A #4 tx | block | 1 | 2 | 1110994 | 1110994 | 1110994 | 12..12 |
| A #5 tx | block | 1 | 2 | 868335 | 868335 | 868335 | 14..14 |
| A #6 tx | block | 1 | 2 | 857935 | 857935 | 857935 | 16..16 |
| A #7 tx | block | 1 | 2 | 1365610 | 1365610 | 1365610 | 18..18 |
| A #8 balance | block | 1 | 2 | 334446 | 334446 | 334446 | 20..20 |
| A #9 config | block | 1 | 2 | 586794 | 586794 | 586794 | 22..22 |
| A #10 tx | block | 1 | 2 | 600775 | 600775 | 600775 | 24..24 |
| A #11 tx | block | 1 | 2 | 601658 | 601658 | 601658 | 26..26 |
| reads | state | 1 | 2 | 262 | 262 | 262 | 46..46 |
| reads | balance | 7 | 1,2 | 14 | 15 | 20 | 28..34 |
| reads | utxos | 1 | 1 | 56 | 56 | 56 | 45..45 |
| reads | by hash | 1 | 1 | 2725 | 2725 | 2725 | 44..44 |
| reads | by sequence | 9 | 1,2 | 77 | 2773 | 2939 | 35..43 |
| A restart genesis-anchored 12 | restart | 1 | 2 | 1902728 | 1902728 | 1902728 | 48..48 |
| A #12 tx | block | 1 | 2 | 861167 | 861167 | 861167 | 50..50 |
| A #13 deviation | block | 1 | 2 | 601452 | 601452 | 601452 | 52..52 |
| A support member x3 | support | 3 | 1 | 266911 | 269745 | 269872 | 54..56 |
| A support non-member | support | 1 | 2 | 8930 | 8930 | 8930 | 58..58 |
| A support duplicate | support | 1 | 2 | 2601 | 2601 | 2601 | 60..60 |
| A #14 evidence | block | 1 | 2 | 1769998 | 1769998 | 1769998 | 62..62 |
| A #15 tx | block | 1 | 2 | 601305 | 601305 | 601305 | 64..64 |
| A #16 balance | block | 1 | 2 | 341283 | 341283 | 341283 | 66..66 |
| S #17 config replay | block | 1 | 2 | 590924 | 590924 | 590924 | 68..68 |
| S #18 scan n=1 d=1 r=0 | block | 1 | 2 | 614979 | 614979 | 614979 | 70..70 |
| S #19 scan n=1 d=8 r=4 | block | 1 | 2 | 610212 | 610212 | 610212 | 72..72 |
| S #20 scan n=18 d=8 r=4 | block | 1 | 2 | 5025489 | 5025489 | 5025489 | 74..74 |
| S #21 scan n=1 d=2 r=1 | block | 1 | 2 | 598829 | 598829 | 598829 | 76..76 |
| S #22 scan n=1 d=3 r=2 | block | 1 | 2 | 606935 | 606935 | 606935 | 78..78 |
| S #23 scan n=1 d=4 r=3 | block | 1 | 2 | 606603 | 606603 | 606603 | 80..80 |
| S #24 balance replay | block | 1 | 2 | 337502 | 337502 | 337502 | 82..82 |
| S #25 config replay | block | 1 | 2 | 588674 | 588674 | 588674 | 84..84 |
| S #26 scan n=1 d=5 r=2 | block | 1 | 2 | 611350 | 611350 | 611350 | 86..86 |
| S #27 scan n=1 d=6 r=3 | block | 1 | 2 | 611107 | 611107 | 611107 | 88..88 |
| S #28 scan n=1 d=7 r=4 | block | 1 | 2 | 611208 | 611208 | 611208 | 90..90 |
| S #29 scan n=1 d=8 r=5 | block | 1 | 2 | 614536 | 614536 | 614536 | 92..92 |
| S #30 scan n=18 d=8 r=5 | block | 1 | 2 | 5030135 | 5030135 | 5030135 | 94..94 |
| S #31 scan n=1 d=1 r=0 | block | 1 | 2 | 600460 | 600460 | 600460 | 96..96 |
| M #32 balance replay | block | 1 | 2 | 332652 | 332652 | 332652 | 98..98 |
| M #33 config replay | block | 1 | 2 | 591946 | 591946 | 591946 | 100..100 |
| M tx accept anchor h x80 | tx | 80 | 2 | 254100 | 259875.5 | 265291 | 102..181 |
| M tx accept anchor h+1-W x8 | tx | 8 | 2 | 271144 | 272390.5 | 277175 | 183..190 |
| M tx accept high fee x4 | tx | 4 | 2 | 257450 | 259690.5 | 261164 | 192..195 |
| M tx defer unknown node x12 | tx | 12 | 5 | 3483 | 3530.0 | 3608 | 197..208 |
| M tx defer short balance x12 | tx | 12 | 5 | 259083 | 259884.5 | 262725 | 210..221 |
| M tx defer vote target x12 | tx | 12 | 5 | 257408 | 259739.0 | 262846 | 223..234 |
| M tx duplicate in mempool x2 | tx | 2 | 4 | 2090 | 2103.0 | 2116 | 236..237 |
| M tx reject bad signature | tx | 1 | 6 | 262208 | 262208 | 262208 | 239..239 |
| M tx reject fee below minimum | tx | 1 | 6 | 3000 | 3000 | 3000 | 241..241 |
| M tx reject anchor below window | tx | 1 | 6 | 2009 | 2009 | 2009 | 243..243 |
| M tx already confirmed | tx | 1 | 3 | 6080 | 6080 | 6080 | 245..245 |
| M #34 pool block 13 tx | block | 1 | 2 | 428789 | 428789 | 428789 | 247..247 |
| M tx accept high fee x3 | tx | 3 | 2 | 259702 | 260212 | 260380 | 249..251 |
| M #35 pool block FR13 | block | 1 | 4 | 413678 | 413678 | 413678 | 253..253 |
| reads | state | 1 | 3 | 337 | 337 | 337 | 273..273 |
| reads | balance | 7 | 1,2 | 13 | 15 | 21 | 255..261 |
| reads | utxos | 1 | 1 | 56 | 56 | 56 | 272..272 |
| reads | by hash | 1 | 1 | 2748 | 2748 | 2748 | 271..271 |
| reads | by sequence | 9 | 1,2 | 73 | 2788 | 2964 | 262..270 |
| M restart window-anchored W8 | restart | 1 | 2 | 1034404 | 1034404 | 1034404 | 275..275 |
| reads | state | 1 | 2 | 3114 | 3114 | 3114 | 295..295 |
| reads | balance | 7 | 1,2 | 13 | 15 | 21 | 277..283 |
| reads | utxos | 1 | 1 | 56 | 56 | 56 | 294..294 |
| reads | by hash | 1 | 1 | 2749 | 2749 | 2749 | 293..293 |
| reads | by sequence | 9 | 1,2 | 73 | 2791 | 2923 | 284..292 |
| B erase | erase | 1 | 1 | 257105 | 257105 | 257105 | 297..297 |
| B #5 tx | block | 1 | 2 | 59401 | 59401 | 59401 | 299..299 |
| B #6 tx | block | 1 | 2 | 66244 | 66244 | 66244 | 301..301 |
| B #7 tx | block | 1 | 2 | 63052 | 63052 | 63052 | 303..303 |
| B #8 balance | block | 1 | 2 | 63536 | 63536 | 63536 | 305..305 |
| B #9 config | block | 1 | 2 | 318164 | 318164 | 318164 | 307..307 |
| B #10 tx | block | 1 | 2 | 65753 | 65753 | 65753 | 309..309 |
| B #11 tx | block | 1 | 2 | 59878 | 59878 | 59878 | 311..311 |
| B #12 tx | block | 1 | 2 | 62359 | 62359 | 62359 | 313..313 |
| B #13 tx | block | 1 | 2 | 59520 | 59520 | 59520 | 315..315 |
| B #14 evidence | block | 1 | 2 | 63565 | 63565 | 63565 | 317..317 |
| B #15 tx | block | 1 | 2 | 55935 | 55935 | 55935 | 319..319 |
| B #16 balance | block | 1 | 2 | 5767941 | 5767941 | 5767941 | 321..321 |
| reads | state | 1 | 2 | 262 | 262 | 262 | 341..341 |
| reads | balance | 7 | 1,2 | 14 | 15 | 20 | 323..329 |
| reads | utxos | 1 | 1 | 57 | 57 | 57 | 340..340 |
| reads | by hash | 1 | 1 | 2740 | 2740 | 2740 | 339..339 |
| reads | by sequence | 9 | 1,2 | 77 | 2758 | 2940 | 330..338 |
| B restart window-anchored W8 | restart | 1 | 2 | 6114069 | 6114069 | 6114069 | 343..343 |
| reads | state | 1 | 2 | 260 | 260 | 260 | 363..363 |
| reads | balance | 7 | 1,2 | 15 | 15 | 20 | 345..351 |
| reads | utxos | 1 | 1 | 56 | 56 | 56 | 362..362 |
| reads | by hash | 1 | 1 | 2793 | 2793 | 2793 | 361..361 |
| reads | by sequence | 9 | 1,2 | 78 | 2784 | 2966 | 352..360 |
| C erase | erase | 1 | 1 | 257024 | 257024 | 257024 | 365..365 |
| C #10 tx | block | 1 | 2 | 57810 | 57810 | 57810 | 367..367 |
| C #11 tx | block | 1 | 2 | 64691 | 64691 | 64691 | 369..369 |
| C #12 tx | block | 1 | 2 | 62585 | 62585 | 62585 | 371..371 |
| C #13 tx | block | 1 | 2 | 61537 | 61537 | 61537 | 373..373 |
| C #14 tx | block | 1 | 2 | 59836 | 59836 | 59836 | 375..375 |
| C #15 tx | block | 1 | 2 | 64669 | 64669 | 64669 | 377..377 |
| C #16 balance | block | 1 | 2 | 57589 | 57589 | 57589 | 379..379 |
| C #17 config | block | 1 | 2 | 319089 | 319089 | 319089 | 381..381 |
| C #18 tx | block | 1 | 2 | 59443 | 59443 | 59443 | 383..383 |
| C #19 tx | block | 1 | 2 | 62125 | 62125 | 62125 | 385..385 |
| C #20 tx | block | 1 | 2 | 58629 | 58629 | 58629 | 387..387 |
| C #21 tx | block | 1 | 2 | 62232 | 62232 | 62232 | 389..389 |
| C #22 tx | block | 1 | 2 | 56746 | 56746 | 56746 | 391..391 |
| C #23 tx | block | 1 | 2 | 63646 | 63646 | 63646 | 393..393 |
| C #24 tx | block | 1 | 2 | 61668 | 61668 | 61668 | 395..395 |
| C #25 tx | block | 1 | 2 | 63912 | 63912 | 63912 | 397..397 |
| C #26 tx | block | 1 | 2 | 61266 | 61266 | 61266 | 399..399 |
| C #27 tx | block | 1 | 2 | 65262 | 65262 | 65262 | 401..401 |
| C #28 tx | block | 1 | 2 | 63162 | 63162 | 63162 | 403..403 |
| C #29 tx | block | 1 | 2 | 65384 | 65384 | 65384 | 405..405 |
| C #30 deviation | block | 1 | 2 | 64475 | 64475 | 64475 | 407..407 |
| C #31 evidence | block | 1 | 2 | 65187 | 65187 | 65187 | 409..409 |
| C #32 balance | block | 1 | 2 | 56339 | 56339 | 56339 | 411..411 |
| C #33 config | block | 1 | 2 | 10122015 | 10122015 | 10122015 | 413..413 |
| reads | state | 1 | 2 | 258 | 258 | 258 | 441..441 |
| reads | balance | 7 | 1,2 | 14 | 14 | 21 | 415..421 |
| reads | utxos | 1 | 1 | 63 | 63 | 63 | 440..440 |
| reads | by hash | 1 | 1 | 2770 | 2770 | 2770 | 439..439 |
| reads | by sequence | 17 | 1,2 | 79 | 2769 | 2957 | 422..438 |
| C restart window-anchored W16 | restart | 1 | 2 | 10270290 | 10270290 | 10270290 | 443..443 |
| T #34 scan n=1 d=16 r=12 | block | 1 | 2 | 622969 | 622969 | 622969 | 445..445 |
| T #35 scan n=18 d=16 r=12 | block | 1 | 2 | 5055435 | 5055435 | 5055435 | 447..447 |
| T #36 scan n=1 d=8 r=4 | block | 1 | 2 | 608986 | 608986 | 608986 | 449..449 |
| T #37 scan n=1 d=16 r=12 | block | 1 | 2 | 636495 | 636495 | 636495 | 451..451 |
| T #38 scan n=18 d=16 r=12 | block | 1 | 2 | 5057037 | 5057037 | 5057037 | 453..453 |
| reads | state | 1 | 2 | 10368 | 10368 | 10368 | 481..481 |
| reads | balance | 7 | 1,2 | 13 | 15 | 20 | 455..461 |
| reads | utxos | 1 | 1 | 63 | 63 | 63 | 480..480 |
| reads | by hash | 1 | 1 | 2695 | 2695 | 2695 | 479..479 |
| reads | by sequence | 17 | 1,2 | 79 | 2890 | 2961 | 462..478 |

Per-record times are in the log (`R <idx> <kind> <expect> <got> us=<t>`).
