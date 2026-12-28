# RP2040 timing bench — schnorr-s115

Source log: `schnorr-s115.log`. Times in µs (1 µs embassy timer).

Node-seed derivation (8 runs): min 424, median 442.0, max 1344

Signing, one `CryptoTrait::sign` (8 runs): min 160034, median 160110.0, max 160537

Core 0 painted high-water: 26588 B

Answers against the replay on the computer: 375 on the board, 0 differ or are missing.


Head line on the console, room in the queue: median 90.5 µs (max 160); full queue: median 9 µs, 38 of 61 lines lost.

- lost lines are counted: yes
- a notice stands before a line and has its level: yes
- a long line is cut and ended: yes

| Phase | Kind | n | outcomes | min | median | max | records |
|---|---|---:|---|---:|---:|---:|---|
| A erase | erase | 1 | 1 | 256892 | 256892 | 256892 | 2..2 |
| A #1 collecting | block | 1 | 2 | 278373 | 278373 | 278373 | 4..4 |
| A #0 genesis pass | block | 1 | 2 | 1384424 | 1384424 | 1384424 | 6..6 |
| A #2 tx | block | 1 | 2 | 2732318 | 2732318 | 2732318 | 8..8 |
| A #3 tx | block | 1 | 2 | 517539 | 517539 | 517539 | 10..10 |
| A #4 tx | block | 1 | 2 | 965922 | 965922 | 965922 | 12..12 |
| A #5 tx | block | 1 | 2 | 755122 | 755122 | 755122 | 14..14 |
| A #6 tx | block | 1 | 2 | 747091 | 747091 | 747091 | 16..16 |
| A #7 tx | block | 1 | 2 | 1186866 | 1186866 | 1186866 | 18..18 |
| A #8 balance | block | 1 | 2 | 297529 | 297529 | 297529 | 20..20 |
| A #9 config | block | 1 | 2 | 514107 | 514107 | 514107 | 22..22 |
| A #10 tx | block | 1 | 2 | 526220 | 526220 | 526220 | 24..24 |
| A #11 tx | block | 1 | 2 | 527303 | 527303 | 527303 | 26..26 |
| reads | state | 1 | 0 | 1091 | 1091 | 1091 | 46..46 |
| reads | balance | 7 | 0 | 765 | 1649 | 1867 | 28..34 |
| reads | utxos | 1 | 0 | 1704 | 1704 | 1704 | 45..45 |
| reads | by hash | 1 | 0 | 9739 | 9739 | 9739 | 44..44 |
| reads | by sequence | 9 | 0 | 859 | 9933 | 10161 | 35..43 |
| A restart genesis-anchored 12 | restart | 1 | 2 | 1721515 | 1721515 | 1721515 | 48..48 |
| A #12 tx | block | 1 | 2 | 752088 | 752088 | 752088 | 50..50 |
| A #13 deviation | block | 1 | 2 | 529736 | 529736 | 529736 | 52..52 |
| A support member x3 | support | 3 | 1 | 231334 | 233433 | 233807 | 54..56 |
| A support non-member | support | 1 | 2 | 9038 | 9038 | 9038 | 58..58 |
| A support duplicate | support | 1 | 2 | 2505 | 2505 | 2505 | 60..60 |
| A #14 evidence | block | 1 | 2 | 1544823 | 1544823 | 1544823 | 62..62 |
| A #15 tx | block | 1 | 2 | 527813 | 527813 | 527813 | 64..64 |
| A #16 balance | block | 1 | 2 | 300774 | 300774 | 300774 | 66..66 |
| S #17 config replay | block | 1 | 2 | 516441 | 516441 | 516441 | 68..68 |
| S #18 scan n=1 d=1 r=0 | block | 1 | 2 | 540872 | 540872 | 540872 | 70..70 |
| S #19 scan n=1 d=8 r=4 | block | 1 | 2 | 535990 | 535990 | 535990 | 72..72 |
| S #20 scan n=18 d=8 r=4 | block | 1 | 2 | 4341965 | 4341965 | 4341965 | 74..74 |
| S #21 scan n=1 d=2 r=1 | block | 1 | 2 | 526655 | 526655 | 526655 | 76..76 |
| S #22 scan n=1 d=3 r=2 | block | 1 | 2 | 531432 | 531432 | 531432 | 78..78 |
| S #23 scan n=1 d=4 r=3 | block | 1 | 2 | 534284 | 534284 | 534284 | 80..80 |
| S #24 balance replay | block | 1 | 2 | 299999 | 299999 | 299999 | 82..82 |
| S #25 config replay | block | 1 | 2 | 514525 | 514525 | 514525 | 84..84 |
| S #26 scan n=1 d=5 r=2 | block | 1 | 2 | 539905 | 539905 | 539905 | 86..86 |
| S #27 scan n=1 d=6 r=3 | block | 1 | 2 | 538023 | 538023 | 538023 | 88..88 |
| S #28 scan n=1 d=7 r=4 | block | 1 | 2 | 540346 | 540346 | 540346 | 90..90 |
| S #29 scan n=1 d=8 r=5 | block | 1 | 2 | 539650 | 539650 | 539650 | 92..92 |
| S #30 scan n=18 d=8 r=5 | block | 1 | 2 | 4347274 | 4347274 | 4347274 | 94..94 |
| S #31 scan n=1 d=1 r=0 | block | 1 | 2 | 525005 | 525005 | 525005 | 96..96 |
| M #32 balance replay | block | 1 | 2 | 293670 | 293670 | 293670 | 98..98 |
| M #33 config replay | block | 1 | 2 | 517950 | 517950 | 517950 | 100..100 |
| M tx accept anchor h x80 | tx | 80 | 2 | 219037 | 223994.5 | 228449 | 102..181 |
| M tx accept anchor h+1-W x8 | tx | 8 | 2 | 235287 | 236479.5 | 240503 | 183..190 |
| M tx accept high fee x4 | tx | 4 | 2 | 222075 | 223825.0 | 225002 | 192..195 |
| M tx defer unknown node x12 | tx | 12 | 5 | 3396 | 3438.5 | 3523 | 197..208 |
| M tx defer short balance x12 | tx | 12 | 5 | 223084 | 223995.0 | 226311 | 210..221 |
| M tx defer vote target x12 | tx | 12 | 5 | 221801 | 223904.5 | 226539 | 223..234 |
| M tx duplicate in mempool x2 | tx | 2 | 4 | 2012 | 2036.5 | 2061 | 236..237 |
| M tx reject bad signature | tx | 1 | 6 | 225699 | 225699 | 225699 | 239..239 |
| M tx reject fee below minimum | tx | 1 | 6 | 2945 | 2945 | 2945 | 241..241 |
| M tx reject anchor below window | tx | 1 | 6 | 1949 | 1949 | 1949 | 243..243 |
| M tx already confirmed | tx | 1 | 3 | 6027 | 6027 | 6027 | 245..245 |
| M #34 pool block 13 tx | block | 1 | 2 | 391880 | 391880 | 391880 | 247..247 |
| M tx accept high fee x3 | tx | 3 | 2 | 223947 | 224227 | 224382 | 249..251 |
| M #35 pool block FR13 | block | 1 | 4 | 373577 | 373577 | 373577 | 253..253 |
| reads | state | 1 | 0 | 1169 | 1169 | 1169 | 273..273 |
| reads | balance | 7 | 0 | 760 | 1673 | 1829 | 255..261 |
| reads | utxos | 1 | 0 | 1735 | 1735 | 1735 | 272..272 |
| reads | by hash | 1 | 0 | 10509 | 10509 | 10509 | 271..271 |
| reads | by sequence | 9 | 0 | 860 | 9976 | 11401 | 262..270 |
| M restart window-anchored W8 | restart | 1 | 2 | 995460 | 995460 | 995460 | 275..275 |
| reads | state | 1 | 0 | 3616 | 3616 | 3616 | 295..295 |
| reads | balance | 7 | 0 | 761 | 1656 | 1877 | 277..283 |
| reads | utxos | 1 | 0 | 1714 | 1714 | 1714 | 294..294 |
| reads | by hash | 1 | 0 | 10480 | 10480 | 10480 | 293..293 |
| reads | by sequence | 9 | 0 | 881 | 9889 | 11397 | 284..292 |
| B erase | erase | 1 | 1 | 256879 | 256879 | 256879 | 297..297 |
| B #5 tx | block | 1 | 2 | 58097 | 58097 | 58097 | 299..299 |
| B #6 tx | block | 1 | 2 | 64472 | 64472 | 64472 | 301..301 |
| B #7 tx | block | 1 | 2 | 61106 | 61106 | 61106 | 303..303 |
| B #8 balance | block | 1 | 2 | 64476 | 64476 | 64476 | 305..305 |
| B #9 config | block | 1 | 2 | 278260 | 278260 | 278260 | 307..307 |
| B #10 tx | block | 1 | 2 | 62517 | 62517 | 62517 | 309..309 |
| B #11 tx | block | 1 | 2 | 57946 | 57946 | 57946 | 311..311 |
| B #12 tx | block | 1 | 2 | 60026 | 60026 | 60026 | 313..313 |
| B #13 tx | block | 1 | 2 | 57326 | 57326 | 57326 | 315..315 |
| B #14 evidence | block | 1 | 2 | 63308 | 63308 | 63308 | 317..317 |
| B #15 tx | block | 1 | 2 | 55241 | 55241 | 55241 | 319..319 |
| B #16 balance | block | 1 | 2 | 5035288 | 5035288 | 5035288 | 321..321 |
| reads | state | 1 | 0 | 1065 | 1065 | 1065 | 341..341 |
| reads | balance | 7 | 0 | 788 | 1645 | 1911 | 323..329 |
| reads | utxos | 1 | 0 | 1717 | 1717 | 1717 | 340..340 |
| reads | by hash | 1 | 0 | 9939 | 9939 | 9939 | 339..339 |
| reads | by sequence | 9 | 0 | 851 | 9955 | 9987 | 330..338 |
| B restart window-anchored W8 | restart | 1 | 2 | 5346245 | 5346245 | 5346245 | 343..343 |
| reads | state | 1 | 0 | 1070 | 1070 | 1070 | 363..363 |
| reads | balance | 7 | 0 | 774 | 1634 | 1889 | 345..351 |
| reads | utxos | 1 | 0 | 1738 | 1738 | 1738 | 362..362 |
| reads | by hash | 1 | 0 | 9969 | 9969 | 9969 | 361..361 |
| reads | by sequence | 9 | 0 | 883 | 9907 | 10012 | 352..360 |
| C erase | erase | 1 | 1 | 256828 | 256828 | 256828 | 365..365 |
| C #10 tx | block | 1 | 2 | 57428 | 57428 | 57428 | 367..367 |
| C #11 tx | block | 1 | 2 | 65670 | 65670 | 65670 | 369..369 |
| C #12 tx | block | 1 | 2 | 60734 | 60734 | 60734 | 371..371 |
| C #13 tx | block | 1 | 2 | 64138 | 64138 | 64138 | 373..373 |
| C #14 tx | block | 1 | 2 | 59098 | 59098 | 59098 | 375..375 |
| C #15 tx | block | 1 | 2 | 61261 | 61261 | 61261 | 377..377 |
| C #16 balance | block | 1 | 2 | 58145 | 58145 | 58145 | 379..379 |
| C #17 config | block | 1 | 2 | 283923 | 283923 | 283923 | 381..381 |
| C #18 tx | block | 1 | 2 | 59218 | 59218 | 59218 | 383..383 |
| C #19 tx | block | 1 | 2 | 63152 | 63152 | 63152 | 385..385 |
| C #20 tx | block | 1 | 2 | 58062 | 58062 | 58062 | 387..387 |
| C #21 tx | block | 1 | 2 | 61295 | 61295 | 61295 | 389..389 |
| C #22 tx | block | 1 | 2 | 56076 | 56076 | 56076 | 391..391 |
| C #23 tx | block | 1 | 2 | 60306 | 60306 | 60306 | 393..393 |
| C #24 tx | block | 1 | 2 | 61098 | 61098 | 61098 | 395..395 |
| C #25 tx | block | 1 | 2 | 61370 | 61370 | 61370 | 397..397 |
| C #26 tx | block | 1 | 2 | 61079 | 61079 | 61079 | 399..399 |
| C #27 tx | block | 1 | 2 | 63257 | 63257 | 63257 | 401..401 |
| C #28 tx | block | 1 | 2 | 61017 | 61017 | 61017 | 403..403 |
| C #29 tx | block | 1 | 2 | 63015 | 63015 | 63015 | 405..405 |
| C #30 deviation | block | 1 | 2 | 61013 | 61013 | 61013 | 407..407 |
| C #31 evidence | block | 1 | 2 | 64873 | 64873 | 64873 | 409..409 |
| C #32 balance | block | 1 | 2 | 54472 | 54472 | 54472 | 411..411 |
| C #33 config | block | 1 | 2 | 8813685 | 8813685 | 8813685 | 413..413 |
| reads | state | 1 | 0 | 1100 | 1100 | 1100 | 441..441 |
| reads | balance | 7 | 0 | 754 | 1625 | 1884 | 415..421 |
| reads | utxos | 1 | 0 | 1762 | 1762 | 1762 | 440..440 |
| reads | by hash | 1 | 0 | 9786 | 9786 | 9786 | 439..439 |
| reads | by sequence | 17 | 0 | 886 | 9924 | 10138 | 422..438 |
| C restart window-anchored W16 | restart | 1 | 2 | 8965277 | 8965277 | 8965277 | 443..443 |
| T #34 scan n=1 d=16 r=12 | block | 1 | 2 | 549143 | 549143 | 549143 | 445..445 |
| T #35 scan n=18 d=16 r=12 | block | 1 | 2 | 4373912 | 4373912 | 4373912 | 447..447 |
| T #36 scan n=1 d=8 r=4 | block | 1 | 2 | 537384 | 537384 | 537384 | 449..449 |
| T #37 scan n=1 d=16 r=12 | block | 1 | 2 | 563439 | 563439 | 563439 | 451..451 |
| T #38 scan n=18 d=16 r=12 | block | 1 | 2 | 4370909 | 4370909 | 4370909 | 453..453 |
| reads | state | 1 | 0 | 10892 | 10892 | 10892 | 481..481 |
| reads | balance | 7 | 0 | 771 | 1614 | 1881 | 455..461 |
| reads | utxos | 1 | 0 | 1722 | 1722 | 1722 | 480..480 |
| reads | by hash | 1 | 0 | 11229 | 11229 | 11229 | 479..479 |
| reads | by sequence | 17 | 0 | 841 | 9921 | 11469 | 462..478 |

Per-record times are in the log (`R <idx> <kind> <expect> <got> us=<t>`).
