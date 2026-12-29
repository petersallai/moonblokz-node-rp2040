# RP2040 timing bench — schnorr-parity-s115r

Source log: `schnorr-parity-s115r.log`. Times in µs (1 µs embassy timer).

Node-seed derivation (8 runs): min 435, median 447.5, max 1333

Signing, one `CryptoTrait::sign` (8 runs): min 188029, median 188089.0, max 188554

Core 0 painted high-water: 28284 B

Answers against the replay on the computer: 878 on the board, 0 differ or are missing.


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

Head line on the console, room in the queue: median 194.5 µs (max 254); full queue: median 8.5 µs, 8 of 153 lines lost.

- lost lines are counted: yes
- a notice stands before a line and has its level: yes
- a long line is cut and ended: yes

| Phase | Kind | n | outcomes | min | median | max | records |
|---|---|---:|---|---:|---:|---:|---|
| wealthy | tick | 12 | 1,3,6 | 3732 | 4179.0 | 526975 | 8..46 |
| wealthy | genesis | 1 | 1 | 2501297 | 2501297 | 2501297 | 4..4 |
| wealthy | local tx | 2 | 1 | 267180 | 391788.5 | 516397 | 6..18 |
| wealthy | balance | 4 | 1 | 14 | 18.5 | 21 | 29..41 |
| wealthy | utxos | 1 | 1 | 52 | 52 | 52 | 42..42 |
| wealthy | by hash | 1 | 1 | 2759 | 2759 | 2759 | 39..39 |
| wealthy | by sequence | 8 | 1,2 | 76 | 1393.5 | 2963 | 31..38 |
| wealthy | erase | 1 | 1 | 256988 | 256988 | 256988 | 2..2 |
| reads | tick | 2 | 1,6 | 4195 | 4435.5 | 4676 | 74..76 |
| reads | state | 1 | 4 | 3449 | 3449 | 3449 | 58..58 |
| reads | balance | 5 | 1,2 | 14 | 15 | 20 | 48..71 |
| reads | utxos | 2 | 1 | 52 | 52.5 | 53 | 57..72 |
| reads | by hash | 2 | 1 | 2722 | 2754.0 | 2786 | 56..69 |
| reads | by sequence | 13 | 1,2 | 76 | 2704 | 2924 | 51..68 |
| reads | restart | 1 | 2 | 634846 | 634846 | 634846 | 59..59 |
| reads | state | 1 | 4 | 3477 | 3477 | 3477 | 88..88 |
| reads | balance | 3 | 1,2 | 15 | 15 | 18 | 78..80 |
| reads | utxos | 1 | 1 | 53 | 53 | 53 | 87..87 |
| reads | by hash | 1 | 1 | 2736 | 2736 | 2736 | 86..86 |
| reads | by sequence | 5 | 1,2 | 80 | 2796 | 2919 | 81..85 |
| supporter | block | 9 | 2,4 | 324414 | 870350 | 3183245 | 93..137 |
| supporter | tx | 4 | 2 | 258517 | 262509.5 | 263482 | 105..111 |
| supporter | support | 4 | 1,2 | 9012 | 268309.0 | 272382 | 129..135 |
| supporter | tick | 3 | 1,6 | 2176 | 2391 | 103939 | 139..155 |
| supporter | request | 6 | 2,3 | 3718 | 5116.5 | 5421 | 113..123 |
| supporter | balance | 2 | 1 | 15 | 18.0 | 21 | 149..150 |
| supporter | utxos | 1 | 1 | 55 | 55 | 55 | 151..151 |
| supporter | by hash | 1 | 1 | 2764 | 2764 | 2764 | 148..148 |
| supporter | by sequence | 8 | 1,2 | 81 | 2834.0 | 3001 | 140..147 |
| supporter | erase | 1 | 1 | 256828 | 256828 | 256828 | 91..91 |
| reads | tick | 2 | 1,6 | 13200 | 13464.5 | 13729 | 190..192 |
| reads | state | 1 | 3 | 262 | 262 | 262 | 174..174 |
| reads | balance | 9 | 1,2 | 14 | 15 | 21 | 157..187 |
| reads | utxos | 2 | 1 | 55 | 55.5 | 56 | 173..188 |
| reads | by hash | 2 | 1 | 2813 | 2818.0 | 2823 | 172..185 |
| reads | by sequence | 16 | 1,2 | 79 | 2813.0 | 2987 | 164..184 |
| reads | restart | 1 | 2 | 2327154 | 2327154 | 2327154 | 175..175 |
| reads | state | 1 | 2 | 3185 | 3185 | 3185 | 211..211 |
| reads | balance | 7 | 1,2 | 14 | 15 | 21 | 194..200 |
| reads | utxos | 1 | 1 | 56 | 56 | 56 | 210..210 |
| reads | by hash | 1 | 1 | 2811 | 2811 | 2811 | 209..209 |
| reads | by sequence | 8 | 1,2 | 79 | 2802.5 | 2980 | 201..208 |
| spender | block | 7 | 2 | 571615 | 601942 | 1317709 | 216..230 |
| spender | tick | 2 | 1,6 | 8541 | 8553.5 | 8566 | 245..247 |
| spender | balance | 2 | 1 | 17 | 18.5 | 20 | 241..242 |
| spender | utxos | 4 | 1 | 3152 | 5529.0 | 5912 | 225..243 |
| spender | by hash | 1 | 1 | 2809 | 2809 | 2809 | 240..240 |
| spender | by sequence | 8 | 1,2 | 78 | 2835.0 | 2999 | 232..239 |
| spender | erase | 1 | 1 | 256805 | 256805 | 256805 | 214..214 |
| reads | tick | 2 | 1,6 | 13621 | 13878.5 | 14136 | 277..279 |
| reads | state | 1 | 2 | 280 | 280 | 280 | 261..261 |
| reads | balance | 5 | 1,2 | 15 | 16 | 20 | 249..274 |
| reads | utxos | 2 | 1 | 5486 | 5528.5 | 5571 | 260..275 |
| reads | by hash | 2 | 1 | 2799 | 2803.0 | 2807 | 259..272 |
| reads | by sequence | 15 | 1,2 | 79 | 2845 | 2983 | 252..271 |
| reads | restart | 1 | 2 | 2272513 | 2272513 | 2272513 | 262..262 |
| reads | state | 1 | 2 | 260 | 260 | 260 | 293..293 |
| reads | balance | 3 | 1,2 | 15 | 19 | 20 | 281..283 |
| reads | utxos | 1 | 1 | 5561 | 5561 | 5561 | 292..292 |
| reads | by hash | 1 | 1 | 2795 | 2795 | 2795 | 291..291 |
| reads | by sequence | 7 | 1,2 | 81 | 2847 | 2981 | 284..290 |
| late spender | block | 6 | 2 | 574651 | 597811.0 | 1316348 | 298..308 |
| late spender | tx | 1 | 5 | 268519 | 268519 | 268519 | 312..312 |
| late spender | tick | 2 | 1,6 | 2569 | 2585.0 | 2601 | 326..328 |
| late spender | local tx | 1 | 7 | 267218 | 267218 | 267218 | 310..310 |
| late spender | balance | 2 | 1 | 16 | 17.5 | 19 | 322..323 |
| late spender | utxos | 1 | 1 | 2864 | 2864 | 2864 | 324..324 |
| late spender | by hash | 1 | 1 | 2716 | 2716 | 2716 | 321..321 |
| late spender | by sequence | 8 | 1,2 | 77 | 2749.5 | 2978 | 313..320 |
| late spender | erase | 1 | 1 | 256708 | 256708 | 256708 | 296..296 |
| reads | tick | 2 | 1,6 | 2593 | 2799.0 | 3005 | 358..360 |
| reads | state | 1 | 3 | 264 | 264 | 264 | 342..342 |
| reads | balance | 5 | 1,2 | 15 | 16 | 20 | 330..355 |
| reads | utxos | 2 | 1 | 2848 | 2858.0 | 2868 | 341..356 |
| reads | by hash | 2 | 1 | 2697 | 2711.5 | 2726 | 340..353 |
| reads | by sequence | 15 | 1,2 | 78 | 2784 | 2981 | 333..352 |
| reads | restart | 1 | 2 | 1717901 | 1717901 | 1717901 | 343..343 |
| reads | state | 1 | 2 | 3126 | 3126 | 3126 | 374..374 |
| reads | balance | 3 | 1,2 | 16 | 16 | 18 | 362..364 |
| reads | utxos | 1 | 1 | 2871 | 2871 | 2871 | 373..373 |
| reads | by hash | 1 | 1 | 2710 | 2710 | 2710 | 372..372 |
| reads | by sequence | 7 | 1,2 | 79 | 2767 | 2970 | 365..371 |
| critic | block | 10 | 1,2,3,5,6 | 3549 | 710187.5 | 3183924 | 379..414 |
| critic | tx | 4 | 2,3,4,6 | 2750 | 4463.0 | 263304 | 400..410 |
| critic | tick | 2 | 3,6 | 87460 | 239399.0 | 391338 | 428..430 |
| critic | local tx | 3 | 5,6,8 | 2740 | 2886 | 6004 | 402..412 |
| critic | state | 1 | 4 | 3479 | 3479 | 3479 | 398..398 |
| critic | balance | 3 | 1,2 | 16 | 18 | 20 | 396..425 |
| critic | utxos | 1 | 1 | 55 | 55 | 55 | 426..426 |
| critic | by hash | 1 | 1 | 2762 | 2762 | 2762 | 423..423 |
| critic | by sequence | 9 | 1,2 | 81 | 2784 | 2961 | 397..422 |
| critic | erase | 1 | 1 | 256885 | 256885 | 256885 | 377..377 |
| reads | tick | 2 | 1,6 | 8209 | 8439.0 | 8669 | 465..467 |
| reads | state | 1 | 2 | 281 | 281 | 281 | 449..449 |
| reads | balance | 9 | 1,2 | 15 | 15 | 21 | 432..462 |
| reads | utxos | 2 | 1 | 55 | 55.5 | 56 | 448..463 |
| reads | by hash | 2 | 1 | 2792 | 2800.5 | 2809 | 447..460 |
| reads | by sequence | 16 | 1,2 | 78 | 2836.0 | 2981 | 439..459 |
| reads | restart | 1 | 2 | 1786138 | 1786138 | 1786138 | 450..450 |
| reads | state | 1 | 2 | 258 | 258 | 258 | 486..486 |
| reads | balance | 7 | 1,2 | 14 | 15 | 21 | 469..475 |
| reads | utxos | 1 | 1 | 55 | 55 | 55 | 485..485 |
| reads | by hash | 1 | 1 | 2811 | 2811 | 2811 | 484..484 |
| reads | by sequence | 8 | 1,2 | 78 | 2817.0 | 2980 | 476..483 |
| patient | block | 7 | 2,8 | 321747 | 868674 | 3188161 | 491..505 |
| patient | tx | 1 | 2 | 263282 | 263282 | 263282 | 503..503 |
| patient | tick | 14 | 1,2,4,6 | 2139 | 33098.0 | 280289 | 507..545 |
| patient | balance | 2 | 1 | 15 | 17.5 | 20 | 539..540 |
| patient | utxos | 1 | 1 | 55 | 55 | 55 | 541..541 |
| patient | by hash | 1 | 1 | 2808 | 2808 | 2808 | 538..538 |
| patient | by sequence | 8 | 1,2 | 79 | 2829.5 | 2969 | 530..537 |
| patient | erase | 1 | 1 | 256941 | 256941 | 256941 | 489..489 |
| reads | tick | 2 | 1,6 | 2410 | 2639.0 | 2868 | 580..582 |
| reads | state | 1 | 3 | 251 | 251 | 251 | 564..564 |
| reads | balance | 9 | 1,2 | 13 | 15 | 20 | 547..577 |
| reads | utxos | 2 | 1 | 55 | 55.5 | 56 | 563..578 |
| reads | by hash | 2 | 1 | 2777 | 2799.5 | 2822 | 562..575 |
| reads | by sequence | 16 | 1,2 | 80 | 2816.0 | 3010 | 554..574 |
| reads | restart | 1 | 2 | 1761908 | 1761908 | 1761908 | 565..565 |
| reads | state | 1 | 2 | 3170 | 3170 | 3170 | 601..601 |
| reads | balance | 7 | 1,2 | 13 | 15 | 18 | 584..590 |
| reads | utxos | 1 | 1 | 55 | 55 | 55 | 600..600 |
| reads | by hash | 1 | 1 | 2836 | 2836 | 2836 | 599..599 |
| reads | by sequence | 8 | 1,2 | 78 | 2831.5 | 2962 | 591..598 |
| stranger | block | 1 | 2 | 57713 | 57713 | 57713 | 617..617 |
| stranger | tx | 1 | 1 | 194 | 194 | 194 | 606..606 |
| stranger | local tx | 1 | 4 | 193 | 193 | 193 | 608..608 |
| stranger | request | 1 | 1 | 202 | 202 | 202 | 610..610 |
| stranger | state | 1 | 1 | 42 | 42 | 42 | 612..612 |
| stranger | balance | 1 | 2 | 13 | 13 | 13 | 613..613 |
| stranger | utxos | 1 | 2 | 15 | 15 | 15 | 615..615 |
| stranger | by sequence | 1 | 2 | 11 | 11 | 11 | 614..614 |
| stranger | erase | 1 | 1 | 256816 | 256816 | 256816 | 604..604 |
| reads | tick | 1 | 1 | 322 | 322 | 322 | 628..628 |
| reads | state | 1 | 1 | 46 | 46 | 46 | 625..625 |
| reads | balance | 2 | 2 | 10 | 11.5 | 13 | 619..620 |
| reads | utxos | 1 | 2 | 15 | 15 | 15 | 624..624 |
| reads | by hash | 1 | 2 | 10 | 10 | 10 | 623..623 |
| reads | by sequence | 2 | 2 | 10 | 10.5 | 11 | 621..622 |
| reads | restart | 1 | 3 | 266488 | 266488 | 266488 | 626..626 |
| reads | state | 1 | 1 | 48 | 48 | 48 | 636..636 |
| reads | balance | 2 | 2 | 11 | 12.0 | 13 | 630..631 |
| reads | utxos | 1 | 2 | 16 | 16 | 16 | 635..635 |
| reads | by hash | 1 | 2 | 10 | 10 | 10 | 634..634 |
| reads | by sequence | 2 | 2 | 9 | 9.5 | 10 | 632..633 |
| crowded | block | 6 | 2 | 68022 | 861267.5 | 3182500 | 641..661 |
| crowded | tx | 164 | 2,5 | 259309 | 265678.5 | 277705 | 665..1153 |
| crowded | tick | 14 | 1,2,3,5,6 | 704 | 9045.5 | 900650 | 643..1171 |
| crowded | local tx | 2 | 2,9 | 268147 | 269261.5 | 270376 | 1091..1155 |
| crowded | request | 3 | 2 | 5908 | 5915 | 5979 | 945..949 |
| crowded | stored | 1 | 1 | 3052 | 3052 | 3052 | 1103..1103 |
| crowded | state | 140 | 2,3 | 186 | 565.0 | 949 | 950..1089 |
| crowded | balance | 2 | 1 | 14 | 17.0 | 20 | 1165..1166 |
| crowded | utxos | 1 | 1 | 55 | 55 | 55 | 1167..1167 |
| crowded | by hash | 1 | 2 | 86 | 86 | 86 | 1164..1164 |
| crowded | by sequence | 8 | 1,2 | 82 | 2852.0 | 2974 | 1156..1163 |
| crowded | erase | 1 | 1 | 257004 | 257004 | 257004 | 639..639 |
| reads | tick | 2 | 1,6 | 4198 | 4427.5 | 4657 | 1206..1208 |
| reads | state | 1 | 2 | 3437 | 3437 | 3437 | 1190..1190 |
| reads | balance | 9 | 1,2 | 13 | 15 | 20 | 1173..1203 |
| reads | utxos | 2 | 1 | 55 | 55.5 | 56 | 1189..1204 |
| reads | by hash | 2 | 1,2 | 85 | 1427.0 | 2769 | 1188..1201 |
| reads | by sequence | 16 | 1,2 | 80 | 2840.0 | 2978 | 1180..1200 |
| reads | restart | 1 | 2 | 3631880 | 3631880 | 3631880 | 1191..1191 |
| reads | state | 1 | 2 | 3153 | 3153 | 3153 | 1227..1227 |
| reads | balance | 7 | 1,2 | 15 | 15 | 18 | 1210..1216 |
| reads | utxos | 1 | 1 | 55 | 55 | 55 | 1226..1226 |
| reads | by hash | 1 | 1 | 2772 | 2772 | 2772 | 1225..1225 |
| reads | by sequence | 8 | 1,2 | 80 | 2840.0 | 2964 | 1217..1224 |

Per-record times are in the log (`R <idx> <kind> <expect> <got> us=<t>`).
