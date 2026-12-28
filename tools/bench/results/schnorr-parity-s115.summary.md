# RP2040 timing bench — schnorr-parity-s115

Source log: `schnorr-parity-s115.log`. Times in µs (1 µs embassy timer).

Node-seed derivation (8 runs): min 515, median 531.0, max 1347

Signing, one `CryptoTrait::sign` (8 runs): min 159987, median 160071.5, max 160544

Core 0 painted high-water: 28252 B

Answers against the replay on the computer: 878 on the board, 0 differ or are missing.


Head line on the console, room in the queue: median 89.0 µs (max 161); full queue: median 9 µs, 38 of 61 lines lost.

- lost lines are counted: yes
- a notice stands before a line and has its level: yes
- a long line is cut and ended: yes

| Phase | Kind | n | outcomes | min | median | max | records |
|---|---|---:|---|---:|---:|---:|---|
| wealthy | tick | 12 | 1,3,6 | 3715 | 4144.0 | 461160 | 8..46 |
| wealthy | genesis | 1 | 0 | 2174490 | 2174490 | 2174490 | 4..4 |
| wealthy | local tx | 2 | 0 | 229067 | 335412.0 | 441757 | 6..18 |
| wealthy | balance | 4 | 0 | 1767 | 1792.0 | 1805 | 29..41 |
| wealthy | utxos | 1 | 0 | 1630 | 1630 | 1630 | 42..42 |
| wealthy | by hash | 1 | 0 | 9111 | 9111 | 9111 | 39..39 |
| wealthy | by sequence | 8 | 0 | 777 | 4981.0 | 9501 | 31..38 |
| wealthy | erase | 1 | 1 | 257002 | 257002 | 257002 | 2..2 |
| reads | tick | 2 | 1,6 | 4200 | 4395.0 | 4590 | 74..76 |
| reads | state | 1 | 0 | 5111 | 5111 | 5111 | 58..58 |
| reads | balance | 5 | 0 | 789 | 1712 | 1835 | 48..71 |
| reads | utxos | 2 | 0 | 1583 | 1638.5 | 1694 | 57..72 |
| reads | by hash | 2 | 0 | 9063 | 9084.0 | 9105 | 56..69 |
| reads | by sequence | 13 | 0 | 773 | 9097 | 9575 | 51..68 |
| reads | restart | 1 | 2 | 596432 | 596432 | 596432 | 59..59 |
| reads | state | 1 | 0 | 5106 | 5106 | 5106 | 88..88 |
| reads | balance | 3 | 0 | 800 | 1757 | 1842 | 78..80 |
| reads | utxos | 1 | 0 | 1690 | 1690 | 1690 | 87..87 |
| reads | by hash | 1 | 0 | 9074 | 9074 | 9074 | 86..86 |
| reads | by sequence | 5 | 0 | 892 | 9170 | 9447 | 81..85 |
| supporter | block | 9 | 2,4 | 283406 | 751735 | 2731010 | 93..137 |
| supporter | tx | 4 | 2 | 221307 | 224761.0 | 225667 | 105..111 |
| supporter | support | 4 | 1,2 | 8539 | 229866.5 | 233343 | 129..135 |
| supporter | tick | 3 | 1,6 | 2110 | 2351 | 103834 | 139..155 |
| supporter | request | 6 | 0 | 3668 | 5069.0 | 5414 | 113..123 |
| supporter | balance | 2 | 0 | 1645 | 1683.0 | 1721 | 149..150 |
| supporter | utxos | 1 | 0 | 1597 | 1597 | 1597 | 151..151 |
| supporter | by hash | 1 | 0 | 9164 | 9164 | 9164 | 148..148 |
| supporter | by sequence | 8 | 0 | 883 | 9321.5 | 10158 | 140..147 |
| supporter | erase | 1 | 1 | 256940 | 256940 | 256940 | 91..91 |
| reads | tick | 2 | 1,6 | 12741 | 12934.0 | 13127 | 190..192 |
| reads | state | 1 | 0 | 1101 | 1101 | 1101 | 174..174 |
| reads | balance | 9 | 0 | 777 | 1608 | 1839 | 157..187 |
| reads | utxos | 2 | 0 | 1615 | 1639.5 | 1664 | 173..188 |
| reads | by hash | 2 | 0 | 9123 | 9136.0 | 9149 | 172..185 |
| reads | by sequence | 16 | 0 | 888 | 9277.0 | 10110 | 164..184 |
| reads | restart | 1 | 2 | 2061189 | 2061189 | 2061189 | 175..175 |
| reads | state | 1 | 0 | 3558 | 3558 | 3558 | 211..211 |
| reads | balance | 7 | 0 | 811 | 1606 | 1822 | 194..200 |
| reads | utxos | 1 | 0 | 1664 | 1664 | 1664 | 210..210 |
| reads | by hash | 1 | 0 | 9128 | 9128 | 9128 | 209..209 |
| reads | by sequence | 8 | 0 | 905 | 9303.0 | 10110 | 201..208 |
| spender | block | 7 | 2 | 498722 | 522490 | 1157381 | 216..230 |
| spender | tick | 2 | 1,6 | 8226 | 8326.5 | 8427 | 245..247 |
| spender | balance | 2 | 0 | 1655 | 1699.5 | 1744 | 241..242 |
| spender | utxos | 4 | 0 | 6720 | 9952.0 | 10962 | 225..243 |
| spender | by hash | 1 | 0 | 9226 | 9226 | 9226 | 240..240 |
| spender | by sequence | 8 | 0 | 819 | 9302.0 | 9598 | 232..239 |
| spender | erase | 1 | 1 | 256977 | 256977 | 256977 | 214..214 |
| reads | tick | 2 | 1,6 | 13571 | 13802.5 | 14034 | 277..279 |
| reads | state | 1 | 0 | 1217 | 1217 | 1217 | 261..261 |
| reads | balance | 5 | 0 | 781 | 1652 | 1875 | 249..274 |
| reads | utxos | 2 | 0 | 10617 | 10618.5 | 10620 | 260..275 |
| reads | by hash | 2 | 0 | 9204 | 9216.0 | 9228 | 259..272 |
| reads | by sequence | 15 | 0 | 836 | 9379 | 9618 | 252..271 |
| reads | restart | 1 | 2 | 2008532 | 2008532 | 2008532 | 262..262 |
| reads | state | 1 | 0 | 1170 | 1170 | 1170 | 293..293 |
| reads | balance | 3 | 0 | 782 | 1667 | 1833 | 281..283 |
| reads | utxos | 1 | 0 | 10547 | 10547 | 10547 | 292..292 |
| reads | by hash | 1 | 0 | 9225 | 9225 | 9225 | 291..291 |
| reads | by sequence | 7 | 0 | 920 | 9399 | 9459 | 284..290 |
| late spender | block | 6 | 2 | 496626 | 521632.0 | 1163377 | 298..308 |
| late spender | tx | 1 | 5 | 230672 | 230672 | 230672 | 312..312 |
| late spender | tick | 2 | 1,6 | 2508 | 2539.0 | 2570 | 326..328 |
| late spender | local tx | 1 | 0 | 229388 | 229388 | 229388 | 310..310 |
| late spender | balance | 2 | 0 | 1676 | 1708.5 | 1741 | 322..323 |
| late spender | utxos | 1 | 0 | 5172 | 5172 | 5172 | 324..324 |
| late spender | by hash | 1 | 0 | 9163 | 9163 | 9163 | 321..321 |
| late spender | by sequence | 8 | 0 | 836 | 9196.5 | 9576 | 313..320 |
| late spender | erase | 1 | 1 | 256929 | 256929 | 256929 | 296..296 |
| reads | tick | 2 | 1,6 | 2568 | 2762.5 | 2957 | 358..360 |
| reads | state | 1 | 0 | 1152 | 1152 | 1152 | 342..342 |
| reads | balance | 5 | 0 | 793 | 1666 | 1792 | 330..355 |
| reads | utxos | 2 | 0 | 5091 | 5105.0 | 5119 | 341..356 |
| reads | by hash | 2 | 0 | 9155 | 9159.0 | 9163 | 340..353 |
| reads | by sequence | 15 | 0 | 789 | 9200 | 9546 | 333..352 |
| reads | restart | 1 | 2 | 1530204 | 1530204 | 1530204 | 343..343 |
| reads | state | 1 | 0 | 3677 | 3677 | 3677 | 374..374 |
| reads | balance | 3 | 0 | 816 | 1633 | 1793 | 362..364 |
| reads | utxos | 1 | 0 | 5109 | 5109 | 5109 | 373..373 |
| reads | by hash | 1 | 0 | 9153 | 9153 | 9153 | 372..372 |
| reads | by sequence | 7 | 0 | 872 | 9203 | 9446 | 365..371 |
| critic | block | 10 | 1,2,3,5,6 | 3523 | 619833.0 | 2733530 | 379..414 |
| critic | tx | 4 | 2,3,4,6 | 2719 | 4433.5 | 225387 | 400..410 |
| critic | tick | 2 | 3,6 | 87977 | 226577.0 | 365177 | 428..430 |
| critic | local tx | 3 | 0 | 2731 | 2861 | 5981 | 402..412 |
| critic | state | 1 | 0 | 5189 | 5189 | 5189 | 398..398 |
| critic | balance | 3 | 0 | 912 | 1641 | 1731 | 396..425 |
| critic | utxos | 1 | 0 | 1643 | 1643 | 1643 | 426..426 |
| critic | by hash | 1 | 0 | 9118 | 9118 | 9118 | 423..423 |
| critic | by sequence | 9 | 0 | 854 | 9251 | 10114 | 397..422 |
| critic | erase | 1 | 1 | 256939 | 256939 | 256939 | 377..377 |
| reads | tick | 2 | 1,6 | 7847 | 8064.0 | 8281 | 465..467 |
| reads | state | 1 | 0 | 1139 | 1139 | 1139 | 449..449 |
| reads | balance | 9 | 0 | 784 | 1613 | 1819 | 432..462 |
| reads | utxos | 2 | 0 | 1629 | 1649.5 | 1670 | 448..463 |
| reads | by hash | 2 | 0 | 9117 | 9147.5 | 9178 | 447..460 |
| reads | by sequence | 16 | 0 | 889 | 9303.5 | 10133 | 439..459 |
| reads | restart | 1 | 2 | 1596521 | 1596521 | 1596521 | 450..450 |
| reads | state | 1 | 0 | 1113 | 1113 | 1113 | 486..486 |
| reads | balance | 7 | 0 | 747 | 1588 | 1819 | 469..475 |
| reads | utxos | 1 | 0 | 1651 | 1651 | 1651 | 485..485 |
| reads | by hash | 1 | 0 | 9120 | 9120 | 9120 | 484..484 |
| reads | by sequence | 8 | 0 | 889 | 9294.0 | 10090 | 476..483 |
| patient | block | 7 | 2,8 | 283193 | 753442 | 2732257 | 491..505 |
| patient | tx | 1 | 2 | 225567 | 225567 | 225567 | 503..503 |
| patient | tick | 14 | 1,2,4,6 | 2083 | 33204.0 | 252480 | 507..545 |
| patient | balance | 2 | 0 | 1636 | 1676.5 | 1717 | 539..540 |
| patient | utxos | 1 | 0 | 1688 | 1688 | 1688 | 541..541 |
| patient | by hash | 1 | 0 | 9102 | 9102 | 9102 | 538..538 |
| patient | by sequence | 8 | 0 | 935 | 9299.5 | 10137 | 530..537 |
| patient | erase | 1 | 1 | 256829 | 256829 | 256829 | 489..489 |
| reads | tick | 2 | 1,6 | 2352 | 2549.0 | 2746 | 580..582 |
| reads | state | 1 | 0 | 1119 | 1119 | 1119 | 564..564 |
| reads | balance | 9 | 0 | 757 | 1613 | 1822 | 547..577 |
| reads | utxos | 2 | 0 | 1636 | 1665.0 | 1694 | 563..578 |
| reads | by hash | 2 | 0 | 9106 | 9113.0 | 9120 | 562..575 |
| reads | by sequence | 16 | 0 | 882 | 9291.5 | 10155 | 554..574 |
| reads | restart | 1 | 2 | 1573783 | 1573783 | 1573783 | 565..565 |
| reads | state | 1 | 0 | 3517 | 3517 | 3517 | 601..601 |
| reads | balance | 7 | 0 | 782 | 1594 | 1837 | 584..590 |
| reads | utxos | 1 | 0 | 1662 | 1662 | 1662 | 600..600 |
| reads | by hash | 1 | 0 | 9144 | 9144 | 9144 | 599..599 |
| reads | by sequence | 8 | 0 | 889 | 9299.5 | 10104 | 591..598 |
| stranger | block | 1 | 2 | 61011 | 61011 | 61011 | 617..617 |
| stranger | tx | 1 | 1 | 203 | 203 | 203 | 606..606 |
| stranger | local tx | 1 | 0 | 195 | 195 | 195 | 608..608 |
| stranger | request | 1 | 0 | 209 | 209 | 209 | 610..610 |
| stranger | state | 1 | 0 | 831 | 831 | 831 | 612..612 |
| stranger | balance | 1 | 0 | 750 | 750 | 750 | 613..613 |
| stranger | utxos | 1 | 0 | 1565 | 1565 | 1565 | 615..615 |
| stranger | by sequence | 1 | 0 | 764 | 764 | 764 | 614..614 |
| stranger | erase | 1 | 1 | 256911 | 256911 | 256911 | 604..604 |
| reads | tick | 1 | 1 | 319 | 319 | 319 | 628..628 |
| reads | state | 1 | 0 | 858 | 858 | 858 | 625..625 |
| reads | balance | 2 | 0 | 747 | 836.0 | 925 | 619..620 |
| reads | utxos | 1 | 0 | 1545 | 1545 | 1545 | 624..624 |
| reads | by hash | 1 | 0 | 768 | 768 | 768 | 623..623 |
| reads | by sequence | 2 | 0 | 723 | 726.5 | 730 | 621..622 |
| reads | restart | 1 | 3 | 266554 | 266554 | 266554 | 626..626 |
| reads | state | 1 | 0 | 813 | 813 | 813 | 636..636 |
| reads | balance | 2 | 0 | 736 | 770.5 | 805 | 630..631 |
| reads | utxos | 1 | 0 | 1588 | 1588 | 1588 | 635..635 |
| reads | by hash | 1 | 0 | 729 | 729 | 729 | 634..634 |
| reads | by sequence | 2 | 0 | 729 | 730.5 | 732 | 632..633 |
| crowded | block | 6 | 2 | 64614 | 745131.5 | 2732390 | 641..661 |
| crowded | tx | 164 | 2,5 | 222572 | 228010.0 | 239337 | 665..1153 |
| crowded | tick | 14 | 1,2,3,5,6 | 738 | 9260.0 | 790332 | 643..1171 |
| crowded | local tx | 2 | 0 | 230055 | 231483.5 | 232912 | 1091..1155 |
| crowded | request | 3 | 0 | 5954 | 5958 | 5986 | 945..949 |
| crowded | stored | 1 | 0 | 10860 | 10860 | 10860 | 1103..1103 |
| crowded | state | 140 | 0 | 1056 | 1425.0 | 1849 | 950..1089 |
| crowded | balance | 2 | 0 | 1651 | 1656.5 | 1662 | 1165..1166 |
| crowded | utxos | 1 | 0 | 1630 | 1630 | 1630 | 1167..1167 |
| crowded | by hash | 1 | 0 | 814 | 814 | 814 | 1164..1164 |
| crowded | by sequence | 8 | 0 | 895 | 9359.0 | 10796 | 1156..1163 |
| crowded | erase | 1 | 1 | 256929 | 256929 | 256929 | 639..639 |
| reads | tick | 2 | 1,6 | 4186 | 4391.0 | 4596 | 1206..1208 |
| reads | state | 1 | 0 | 3810 | 3810 | 3810 | 1190..1190 |
| reads | balance | 9 | 0 | 783 | 1607 | 1775 | 1173..1203 |
| reads | utxos | 2 | 0 | 1642 | 1679.5 | 1717 | 1189..1204 |
| reads | by hash | 2 | 0 | 825 | 5706.5 | 10588 | 1188..1201 |
| reads | by sequence | 16 | 0 | 871 | 9332.0 | 10812 | 1180..1200 |
| reads | restart | 1 | 2 | 3178143 | 3178143 | 3178143 | 1191..1191 |
| reads | state | 1 | 0 | 3570 | 3570 | 3570 | 1227..1227 |
| reads | balance | 7 | 0 | 814 | 1593 | 1810 | 1210..1216 |
| reads | utxos | 1 | 0 | 1700 | 1700 | 1700 | 1226..1226 |
| reads | by hash | 1 | 0 | 10624 | 10624 | 10624 | 1225..1225 |
| reads | by sequence | 8 | 0 | 898 | 9359.5 | 10780 | 1217..1224 |

Per-record times are in the log (`R <idx> <kind> <expect> <got> us=<t>`).
