# RP2040 timing bench — schnorr-creation-s115r

Source log: `schnorr-creation-s115r.log`. Times in µs (1 µs embassy timer).

Node-seed derivation (8 runs): min 445, median 456.5, max 1350

Signing, one `CryptoTrait::sign` (8 runs): min 186590, median 186690.0, max 187181

Core 0 painted high-water: 23256 B

NextCall check against the host self-check: 408 of 408 records match.

Answers against the replay on the computer: 635 on the board, 0 differ or are missing.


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

Head line on the console, room in the queue: median 182.0 µs (max 246); full queue: not measured, 1 of 106 lines lost.

- lost lines are counted: yes
- a notice stands before a line and has its level: yes
- a long line is cut and ended: yes

| Phase | Kind | n | outcomes | min | median | max | records |
|---|---|---:|---|---:|---:|---:|---|
| K1 erase | erase | 1 | 1 | 256808 | 256808 | 256808 | 2..2 |
| K1 #1 collecting | block | 1 | 2 | 314231 | 314231 | 314231 | 4..4 |
| K1 #0 genesis pass | block | 1 | 2 | 1562301 | 1562301 | 1562301 | 6..6 |
| K1 #2 tx | block | 1 | 2 | 3167568 | 3167568 | 3167568 | 8..8 |
| K1 #3 tx | block | 1 | 2 | 587073 | 587073 | 587073 | 10..10 |
| K1 #4 tx | block | 1 | 2 | 1112195 | 1112195 | 1112195 | 12..12 |
| K1 #5 tx | block | 1 | 2 | 863404 | 863404 | 863404 | 15..15 |
| K1 tick replenishment | tick | 1 | 6 | 4787 | 4787 | 4787 | 17..17 |
| K1 tx accept x128 | tx | 128 | 2 | 251829 | 261518.5 | 266462 | 20..147 |
| K1 tick create n=18 | tick | 1 | 3 | 607283 | 607283 | 607283 | 150..150 |
| reads | state | 1 | 3 | 484 | 484 | 484 | 169..169 |
| reads | balance | 7 | 1,2 | 13 | 14 | 21 | 152..158 |
| reads | utxos | 1 | 1 | 55 | 55 | 55 | 168..168 |
| reads | by hash | 1 | 1 | 2754 | 2754 | 2754 | 167..167 |
| reads | by sequence | 8 | 1,2 | 80 | 2854.0 | 2958 | 159..166 |
| K2 erase | erase | 1 | 1 | 256963 | 256963 | 256963 | 171..171 |
| K2 #1 collecting | block | 1 | 2 | 312459 | 312459 | 312459 | 173..173 |
| K2 #0 genesis pass | block | 1 | 2 | 1565136 | 1565136 | 1565136 | 175..175 |
| K2 #2 tx | block | 1 | 2 | 3165701 | 3165701 | 3165701 | 177..177 |
| K2 #3 tx | block | 1 | 2 | 597302 | 597302 | 597302 | 179..179 |
| K2 #4 tx | block | 1 | 2 | 1109864 | 1109864 | 1109864 | 181..181 |
| K2 #5 tx | block | 1 | 2 | 863363 | 863363 | 863363 | 184..184 |
| K2 tick replenishment | tick | 1 | 6 | 4798 | 4798 | 4798 | 186..186 |
| K2 tx accept x128 | tx | 128 | 2 | 251548 | 261475.0 | 266235 | 189..316 |
| K2 tick fillshort n=18 pool=128 | tick | 1 | 1 | 259217 | 259217 | 259217 | 319..319 |
| reads | state | 1 | 3 | 519 | 519 | 519 | 337..337 |
| reads | balance | 7 | 1,2 | 14 | 15 | 20 | 321..327 |
| reads | utxos | 1 | 1 | 54 | 54 | 54 | 336..336 |
| reads | by hash | 1 | 1 | 2757 | 2757 | 2757 | 335..335 |
| reads | by sequence | 7 | 1,2 | 73 | 2780 | 2936 | 328..334 |
| K2b erase | erase | 1 | 1 | 256799 | 256799 | 256799 | 339..339 |
| K2b #1 collecting | block | 1 | 2 | 312312 | 312312 | 312312 | 341..341 |
| K2b #0 genesis pass | block | 1 | 2 | 1565134 | 1565134 | 1565134 | 343..343 |
| K2b #2 tx | block | 1 | 2 | 3166246 | 3166246 | 3166246 | 345..345 |
| K2b #3 tx | block | 1 | 2 | 597118 | 597118 | 597118 | 347..347 |
| K2b #4 tx | block | 1 | 2 | 1109801 | 1109801 | 1109801 | 349..349 |
| K2b #5 tx | block | 1 | 2 | 861461 | 861461 | 861461 | 352..352 |
| K2b tick replenishment | tick | 1 | 6 | 4787 | 4787 | 4787 | 354..354 |
| K2b tx accept x20 | tx | 20 | 2 | 251698 | 261822.5 | 266015 | 357..376 |
| K2b tick fillshort n=18 pool=20 | tick | 1 | 1 | 28468 | 28468 | 28468 | 379..379 |
| reads | state | 1 | 3 | 295 | 295 | 295 | 397..397 |
| reads | balance | 7 | 1,2 | 14 | 14 | 21 | 381..387 |
| reads | utxos | 1 | 1 | 55 | 55 | 55 | 396..396 |
| reads | by hash | 1 | 1 | 2754 | 2754 | 2754 | 395..395 |
| reads | by sequence | 7 | 1,2 | 74 | 2777 | 2936 | 388..394 |
| K3 erase | erase | 1 | 1 | 256914 | 256914 | 256914 | 399..399 |
| K3 #1 collecting | block | 1 | 2 | 314467 | 314467 | 314467 | 401..401 |
| K3 #0 genesis pass | block | 1 | 2 | 1565688 | 1565688 | 1565688 | 403..403 |
| K3 #2 tx | block | 1 | 2 | 3167201 | 3167201 | 3167201 | 405..405 |
| K3 #3 tx | block | 1 | 2 | 587360 | 587360 | 587360 | 407..407 |
| K3 #4 tx | block | 1 | 2 | 1112647 | 1112647 | 1112647 | 409..409 |
| K3 #5 tx | block | 1 | 2 | 861878 | 861878 | 861878 | 412..412 |
| K3 tick replenishment | tick | 1 | 6 | 4793 | 4793 | 4793 | 414..414 |
| K3 tick idle | tick | 1 | 1 | 4305 | 4305 | 4305 | 417..417 |
| K3 tx accept x2 | tx | 2 | 2 | 258810 | 260995.5 | 263181 | 420..421 |
| K3 tick create n=2 | tick | 1 | 3 | 269976 | 269976 | 269976 | 424..424 |
| reads | state | 1 | 4 | 3475 | 3475 | 3475 | 443..443 |
| reads | balance | 7 | 1,2 | 14 | 15 | 21 | 426..432 |
| reads | utxos | 1 | 1 | 55 | 55 | 55 | 442..442 |
| reads | by hash | 1 | 1 | 2813 | 2813 | 2813 | 441..441 |
| reads | by sequence | 8 | 1,2 | 79 | 2830.5 | 2970 | 433..440 |
| R erase | erase | 1 | 1 | 256923 | 256923 | 256923 | 446..446 |
| R #1 collecting | block | 1 | 2 | 314356 | 314356 | 314356 | 448..448 |
| R #0 genesis pass | block | 1 | 2 | 1566151 | 1566151 | 1566151 | 450..450 |
| R #2 tx | block | 1 | 2 | 3168194 | 3168194 | 3168194 | 452..452 |
| R #3 tx | block | 1 | 2 | 585137 | 585137 | 585137 | 454..454 |
| R #4 tx | block | 1 | 2 | 1112393 | 1112393 | 1112393 | 456..456 |
| R #5 tx | block | 1 | 2 | 863158 | 863158 | 863158 | 459..459 |
| R tick replenishment | tick | 1 | 6 | 4305 | 4305 | 4305 | 461..461 |
| R0 Q x8 rep | tx | 8 | 6 | 2404 | 2410.0 | 2477 | 464..471 |
| R1 orphan #9 | block | 1 | 2 | 319033 | 319033 | 319033 | 474..474 |
| R1 tick recovery | tick | 1 | 5 | 3930 | 3930 | 3930 | 477..477 |
| R1 Q x8 rep+rec | tx | 8 | 6 | 2441 | 2453.5 | 2505 | 480..487 |
| R2 tx candidate | tx | 1 | 2 | 261397 | 261397 | 261397 | 490..490 |
| R2 Q x8 rep+rec+cre+gra | tx | 8 | 6 | 2634 | 2651.0 | 2702 | 493..500 |
| R3 #6 held by the top | block | 1 | 8 | 606628 | 606628 | 606628 | 503..503 |
| R3 Q x8 rep+rec+cre+gra+rel | tx | 8 | 6 | 5629 | 5668.0 | 5849 | 506..513 |
| R4 #5 sibling by 1 | block | 1 | 2 | 340285 | 340285 | 340285 | 516..516 |
| R4 tw1 Q x8 rep+rec+cre+gra+rel | tx | 8 | 6 | 11297 | 11353.5 | 11385 | 519..526 |
| R5 #5 sibling by 4 | block | 1 | 2 | 341356 | 341356 | 341356 | 529..529 |
| R5 tw2 Q x8 rep+rec+cre+gra+rel | tx | 8 | 6 | 16486 | 16511.5 | 16551 | 532..539 |
| reads | state | 1 | 2 | 282 | 282 | 282 | 557..557 |
| reads | balance | 7 | 1,2 | 14 | 15 | 21 | 541..547 |
| reads | utxos | 1 | 1 | 54 | 54 | 54 | 556..556 |
| reads | by hash | 1 | 1 | 2766 | 2766 | 2766 | 555..555 |
| reads | by sequence | 7 | 1,2 | 73 | 2749 | 2939 | 548..554 |
| RT erase | erase | 1 | 1 | 256865 | 256865 | 256865 | 559..559 |
| RT #1 collecting | block | 1 | 2 | 315422 | 315422 | 315422 | 561..561 |
| RT #0 genesis pass | block | 1 | 2 | 1563257 | 1563257 | 1563257 | 563..563 |
| RT #2 tx | block | 1 | 2 | 3165957 | 3165957 | 3165957 | 565..565 |
| RT #3 tx | block | 1 | 2 | 585955 | 585955 | 585955 | 567..567 |
| RT #4 tx | block | 1 | 2 | 1110611 | 1110611 | 1110611 | 569..569 |
| RT #5 tx | block | 1 | 2 | 863664 | 863664 | 863664 | 571..571 |
| RT #6 fact | block | 1 | 2 | 593749 | 593749 | 593749 | 573..573 |
| RT #7 tx | block | 1 | 2 | 590096 | 590096 | 590096 | 575..575 |
| RT #8 tx | block | 1 | 2 | 589131 | 589131 | 589131 | 577..577 |
| RT #9 tx | block | 1 | 2 | 593511 | 593511 | 593511 | 579..579 |
| RT #10 tx | block | 1 | 2 | 588437 | 588437 | 588437 | 581..581 |
| RT #11 tx | block | 1 | 2 | 597436 | 597436 | 597436 | 583..583 |
| RT #12 fact | block | 1 | 2 | 591372 | 591372 | 591372 | 586..586 |
| RT tick replenishment | tick | 1 | 6 | 4346 | 4346 | 4346 | 588..588 |
| RT tx candidate | tx | 1 | 2 | 274198 | 274198 | 274198 | 591..591 |
| R6 Q x8 rep+cre+gra d=0 tw=0 | tx | 8 | 6 | 2638 | 2656.0 | 2685 | 594..601 |
| R7 #11 twin by 0 | block | 1 | 2 | 338282 | 338282 | 338282 | 604..604 |
| R7 Q x8 rep+cre+gra d=1 tw=1 | tx | 8 | 6 | 11053 | 11132.0 | 11166 | 607..614 |
| R8 #5 twin by 3 | block | 1 | 2 | 363536 | 363536 | 363536 | 617..617 |
| R8 Q x8 rep+cre+gra d=7 tw=2 | tx | 8 | 6 | 19424 | 19482.5 | 19551 | 620..627 |
| reads | state | 1 | 2 | 276 | 276 | 276 | 652..652 |
| reads | balance | 7 | 1,2 | 14 | 15 | 21 | 629..635 |
| reads | utxos | 1 | 1 | 61 | 61 | 61 | 651..651 |
| reads | by hash | 1 | 1 | 2802 | 2802 | 2802 | 650..650 |
| reads | by sequence | 14 | 1,2 | 74 | 2842.0 | 2946 | 636..649 |
| V erase | erase | 1 | 1 | 256888 | 256888 | 256888 | 654..654 |
| V #1 collecting | block | 1 | 2 | 314342 | 314342 | 314342 | 656..656 |
| V #0 genesis pass | block | 1 | 2 | 1565433 | 1565433 | 1565433 | 658..658 |
| V #2 tx | block | 1 | 2 | 3167744 | 3167744 | 3167744 | 660..660 |
| V #3 tx | block | 1 | 2 | 587408 | 587408 | 587408 | 662..662 |
| V #4 tx | block | 1 | 2 | 1112549 | 1112549 | 1112549 | 664..664 |
| V #5 tx | block | 1 | 2 | 863409 | 863409 | 863409 | 667..667 |
| V tick replenishment | tick | 1 | 6 | 4325 | 4325 | 4325 | 669..669 |
| V tx candidate | tx | 1 | 2 | 261299 | 261299 | 261299 | 672..672 |
| V tick replenishment @1000000 | tick | 1 | 6 | 4899 | 4899 | 4899 | 675..675 |
| V tick deviation | tick | 1 | 3 | 273166 | 273166 | 273166 | 678..678 |
| V orphan #9 | block | 1 | 2 | 320787 | 320787 | 320787 | 681..681 |
| V tick recovery | tick | 1 | 5 | 48508 | 48508 | 48508 | 684..684 |
| V support x2 of m=3 | support | 2 | 1 | 258192 | 263465.0 | 268738 | 687..688 |
| V Q x8 rep+rec+gra+evi | tx | 8 | 6 | 5651 | 5698.0 | 5835 | 691..698 |
| V tick evidence | tick | 1 | 3 | 377695 | 377695 | 377695 | 701..701 |
| reads | state | 1 | 2 | 265 | 265 | 265 | 721..721 |
| reads | balance | 7 | 1,2 | 13 | 15 | 20 | 703..709 |
| reads | utxos | 1 | 1 | 56 | 56 | 56 | 720..720 |
| reads | by hash | 1 | 1 | 2788 | 2788 | 2788 | 719..719 |
| reads | by sequence | 9 | 1,2 | 75 | 2923 | 2969 | 710..718 |
| G1 erase | erase | 1 | 1 | 257034 | 257034 | 257034 | 724..724 |
| G1 #1 collecting | block | 1 | 2 | 314321 | 314321 | 314321 | 726..726 |
| G1 #0 genesis pass | block | 1 | 2 | 1561384 | 1561384 | 1561384 | 728..728 |
| G1 #2 tx | block | 1 | 2 | 3166662 | 3166662 | 3166662 | 730..730 |
| G1 #3 tx | block | 1 | 2 | 585366 | 585366 | 585366 | 732..732 |
| G1 #4 tx | block | 1 | 2 | 1110932 | 1110932 | 1110932 | 734..734 |
| G1 #5 tx | block | 1 | 2 | 863498 | 863498 | 863498 | 737..737 |
| G1 tick replenishment | tick | 1 | 6 | 4346 | 4346 | 4346 | 739..739 |
| G1 tx candidate | tx | 1 | 2 | 261252 | 261252 | 261252 | 742..742 |
| G1 #6 deviation by 5 | block | 1 | 2 | 588407 | 588407 | 588407 | 745..745 |
| G1 tick replenishment @1000000 | tick | 1 | 6 | 2588 | 2588 | 2588 | 748..748 |
| G1 tick support m=3 | tick | 1 | 4 | 278539 | 278539 | 278539 | 751..751 |
| G1 tick sibling_due idle | tick | 1 | 1 | 44746 | 44746 | 44746 | 753..753 |
| reads | state | 1 | 3 | 258 | 258 | 258 | 772..772 |
| reads | balance | 7 | 1,2 | 14 | 15 | 20 | 755..761 |
| reads | utxos | 1 | 1 | 55 | 55 | 55 | 771..771 |
| reads | by hash | 1 | 1 | 2773 | 2773 | 2773 | 770..770 |
| reads | by sequence | 8 | 1,2 | 78 | 2836.5 | 2963 | 762..769 |
| G2 erase | erase | 1 | 1 | 256849 | 256849 | 256849 | 775..775 |
| G2 #1 collecting | block | 1 | 2 | 315242 | 315242 | 315242 | 777..777 |
| G2 #0 genesis pass | block | 1 | 2 | 1562207 | 1562207 | 1562207 | 779..779 |
| G2 #2 tx | block | 1 | 2 | 3165255 | 3165255 | 3165255 | 781..781 |
| G2 #3 tx | block | 1 | 2 | 594685 | 594685 | 594685 | 783..783 |
| G2 #4 tx | block | 1 | 2 | 1106605 | 1106605 | 1106605 | 785..785 |
| G2 #5 tx | block | 1 | 2 | 859370 | 859370 | 859370 | 788..788 |
| G2 tick replenishment | tick | 1 | 6 | 4479 | 4479 | 4479 | 790..790 |
| G2 tx candidate | tx | 1 | 2 | 261584 | 261584 | 261584 | 793..793 |
| G2 #6 deviation by 5 | block | 1 | 2 | 583714 | 583714 | 583714 | 796..796 |
| G2 tick replenishment @1000000 | tick | 1 | 6 | 2674 | 2674 | 2674 | 799..799 |
| G2 tick support m=1 | tick | 1 | 4 | 278623 | 278623 | 278623 | 802..802 |
| G2 tick sibling_due idle | tick | 1 | 1 | 44886 | 44886 | 44886 | 804..804 |
| reads | state | 1 | 3 | 264 | 264 | 264 | 823..823 |
| reads | balance | 7 | 1,2 | 14 | 15 | 20 | 806..812 |
| reads | utxos | 1 | 1 | 55 | 55 | 55 | 822..822 |
| reads | by hash | 1 | 1 | 2764 | 2764 | 2764 | 821..821 |
| reads | by sequence | 8 | 1,2 | 79 | 2840.5 | 2962 | 813..820 |

Per-record times are in the log (`R <idx> <kind> <expect> <got> us=<t>`).
