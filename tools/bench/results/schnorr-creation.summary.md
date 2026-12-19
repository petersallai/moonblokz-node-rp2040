# RP2040 timing bench — schnorr-creation

Source log: `schnorr-creation.log`. Times in µs (1 µs embassy timer).

Node-seed derivation (8 runs): min 407, median 427.5, max 1345

Signing, one `CryptoTrait::sign` (8 runs): min 162152, median 162216.5, max 162631

Core 0 painted high-water: 24688 B

NextCall check against the host self-check: 359 of 359 records match.

| Phase | Kind | n | outcomes | min | median | max | records |
|---|---|---:|---|---:|---:|---:|---|
| K1 erase | erase | 1 | 1 | 253124 | 253124 | 253124 | 2..2 |
| K1 #1 collecting | block | 1 | 2 | 276082 | 276082 | 276082 | 4..4 |
| K1 #0 genesis pass | block | 1 | 2 | 1389351 | 1389351 | 1389351 | 6..6 |
| K1 #2 tx | block | 1 | 2 | 2736802 | 2736802 | 2736802 | 8..8 |
| K1 #3 tx | block | 1 | 2 | 513538 | 513538 | 513538 | 10..10 |
| K1 #4 tx | block | 1 | 2 | 966714 | 966714 | 966714 | 12..12 |
| K1 #5 tx | block | 1 | 2 | 750125 | 750125 | 750125 | 15..15 |
| K1 tick replenishment | tick | 1 | 6 | 3723 | 3723 | 3723 | 17..17 |
| K1 tx accept x128 | tx | 128 | 2 | 217020 | 225327.0 | 229423 | 20..147 |
| K1 tick create n=18 | tick | 1 | 3 | 580871 | 580871 | 580871 | 150..150 |
| K2 erase | erase | 1 | 1 | 253163 | 253163 | 253163 | 152..152 |
| K2 #1 collecting | block | 1 | 2 | 276026 | 276026 | 276026 | 154..154 |
| K2 #0 genesis pass | block | 1 | 2 | 1386711 | 1386711 | 1386711 | 156..156 |
| K2 #2 tx | block | 1 | 2 | 2736773 | 2736773 | 2736773 | 158..158 |
| K2 #3 tx | block | 1 | 2 | 521165 | 521165 | 521165 | 160..160 |
| K2 #4 tx | block | 1 | 2 | 962687 | 962687 | 962687 | 162..162 |
| K2 #5 tx | block | 1 | 2 | 752256 | 752256 | 752256 | 165..165 |
| K2 tick replenishment | tick | 1 | 6 | 3712 | 3712 | 3712 | 167..167 |
| K2 tx accept x128 | tx | 128 | 2 | 216991 | 225372.5 | 229590 | 170..297 |
| K2 tick fillshort n=18 | tick | 1 | 1 | 257779 | 257779 | 257779 | 300..300 |
| K3 erase | erase | 1 | 1 | 253054 | 253054 | 253054 | 302..302 |
| K3 #1 collecting | block | 1 | 2 | 274957 | 274957 | 274957 | 304..304 |
| K3 #0 genesis pass | block | 1 | 2 | 1380004 | 1380004 | 1380004 | 306..306 |
| K3 #2 tx | block | 1 | 2 | 2737321 | 2737321 | 2737321 | 308..308 |
| K3 #3 tx | block | 1 | 2 | 511677 | 511677 | 511677 | 310..310 |
| K3 #4 tx | block | 1 | 2 | 966825 | 966825 | 966825 | 312..312 |
| K3 #5 tx | block | 1 | 2 | 752212 | 752212 | 752212 | 315..315 |
| K3 tick replenishment | tick | 1 | 6 | 3712 | 3712 | 3712 | 317..317 |
| K3 tick idle | tick | 1 | 1 | 3211 | 3211 | 3211 | 320..320 |
| K3 tx accept x2 | tx | 2 | 2 | 223201 | 224953.0 | 226705 | 323..324 |
| K3 tick create n=2 | tick | 1 | 3 | 246246 | 246246 | 246246 | 327..327 |
| R erase | erase | 1 | 1 | 253091 | 253091 | 253091 | 330..330 |
| R #1 collecting | block | 1 | 2 | 274155 | 274155 | 274155 | 332..332 |
| R #0 genesis pass | block | 1 | 2 | 1388069 | 1388069 | 1388069 | 334..334 |
| R #2 tx | block | 1 | 2 | 2737205 | 2737205 | 2737205 | 336..336 |
| R #3 tx | block | 1 | 2 | 513559 | 513559 | 513559 | 338..338 |
| R #4 tx | block | 1 | 2 | 966729 | 966729 | 966729 | 340..340 |
| R #5 tx | block | 1 | 2 | 749928 | 749928 | 749928 | 343..343 |
| R tick replenishment | tick | 1 | 6 | 3127 | 3127 | 3127 | 345..345 |
| R0 Q x8 rep | tx | 8 | 6 | 1350 | 1359.0 | 1422 | 348..355 |
| R1 orphan #9 | block | 1 | 2 | 280546 | 280546 | 280546 | 358..358 |
| R1 tick recovery | tick | 1 | 5 | 2883 | 2883 | 2883 | 361..361 |
| R1 Q x8 rep+rec | tx | 8 | 6 | 1372 | 1386.5 | 1449 | 364..371 |
| R2 tx candidate | tx | 1 | 2 | 225303 | 225303 | 225303 | 374..374 |
| R2 Q x8 rep+rec+cre+gra | tx | 8 | 6 | 1528 | 1542.0 | 1665 | 377..384 |
| R3 #6 held by the top | block | 1 | 8 | 535351 | 535351 | 535351 | 387..387 |
| R3 Q x8 rep+rec+cre+gra+rel | tx | 8 | 6 | 4662 | 4699.5 | 4909 | 390..397 |
| R4 #5 sibling by 1 | block | 1 | 2 | 299475 | 299475 | 299475 | 400..400 |
| R4 tw1 Q x8 rep+rec+cre+gra+rel | tx | 8 | 6 | 10318 | 10329.5 | 10433 | 403..410 |
| R5 #5 sibling by 4 | block | 1 | 2 | 302095 | 302095 | 302095 | 413..413 |
| R5 tw2 Q x8 rep+rec+cre+gra+rel | tx | 8 | 6 | 15265 | 15316.5 | 15438 | 416..423 |
| V erase | erase | 1 | 1 | 253069 | 253069 | 253069 | 425..425 |
| V #1 collecting | block | 1 | 2 | 275645 | 275645 | 275645 | 427..427 |
| V #0 genesis pass | block | 1 | 2 | 1390641 | 1390641 | 1390641 | 429..429 |
| V #2 tx | block | 1 | 2 | 2736808 | 2736808 | 2736808 | 431..431 |
| V #3 tx | block | 1 | 2 | 513783 | 513783 | 513783 | 433..433 |
| V #4 tx | block | 1 | 2 | 966912 | 966912 | 966912 | 435..435 |
| V #5 tx | block | 1 | 2 | 751940 | 751940 | 751940 | 438..438 |
| V tick replenishment | tick | 1 | 6 | 3126 | 3126 | 3126 | 440..440 |
| V tx candidate | tx | 1 | 2 | 225188 | 225188 | 225188 | 443..443 |
| V tick replenishment @500000 | tick | 1 | 6 | 3336 | 3336 | 3336 | 446..446 |
| V tick replenishment @1000000 | tick | 1 | 6 | 3975 | 3975 | 3975 | 449..449 |
| V tick deviation | tick | 1 | 3 | 247479 | 247479 | 247479 | 452..452 |
| V orphan #9 | block | 1 | 2 | 284348 | 284348 | 284348 | 455..455 |
| V tick recovery | tick | 1 | 5 | 47961 | 47961 | 47961 | 458..458 |
| V support x2 of m=3 | support | 2 | 1 | 223005 | 227833.0 | 232661 | 461..462 |
| V Q x8 rep+rec+gra+evi | tx | 8 | 6 | 4813 | 4862.0 | 5091 | 465..472 |
| V tick evidence | tick | 1 | 3 | 343347 | 343347 | 343347 | 475..475 |
| G1 erase | erase | 1 | 1 | 253223 | 253223 | 253223 | 478..478 |
| G1 #1 collecting | block | 1 | 2 | 276186 | 276186 | 276186 | 480..480 |
| G1 #0 genesis pass | block | 1 | 2 | 1383648 | 1383648 | 1383648 | 482..482 |
| G1 #2 tx | block | 1 | 2 | 2737334 | 2737334 | 2737334 | 484..484 |
| G1 #3 tx | block | 1 | 2 | 511768 | 511768 | 511768 | 486..486 |
| G1 #4 tx | block | 1 | 2 | 966969 | 966969 | 966969 | 488..488 |
| G1 #5 tx | block | 1 | 2 | 751014 | 751014 | 751014 | 491..491 |
| G1 tick replenishment | tick | 1 | 6 | 3159 | 3159 | 3159 | 493..493 |
| G1 tx candidate | tx | 1 | 2 | 225235 | 225235 | 225235 | 496..496 |
| G1 tick replenishment @500000 | tick | 1 | 6 | 3365 | 3365 | 3365 | 499..499 |
| G1 #6 deviation by 5 | block | 1 | 2 | 516877 | 516877 | 516877 | 502..502 |
| G1 tick replenishment @1000000 | tick | 1 | 6 | 1651 | 1651 | 1651 | 505..505 |
| G1 tick support m=3 | tick | 1 | 4 | 253933 | 253933 | 253933 | 508..508 |
| G1 tick sibling_due idle | tick | 1 | 1 | 44381 | 44381 | 44381 | 510..510 |
| G2 erase | erase | 1 | 1 | 253166 | 253166 | 253166 | 513..513 |
| G2 #1 collecting | block | 1 | 2 | 277271 | 277271 | 277271 | 515..515 |
| G2 #0 genesis pass | block | 1 | 2 | 1387101 | 1387101 | 1387101 | 517..517 |
| G2 #2 tx | block | 1 | 2 | 2735572 | 2735572 | 2735572 | 519..519 |
| G2 #3 tx | block | 1 | 2 | 519951 | 519951 | 519951 | 521..521 |
| G2 #4 tx | block | 1 | 2 | 960759 | 960759 | 960759 | 523..523 |
| G2 #5 tx | block | 1 | 2 | 749480 | 749480 | 749480 | 526..526 |
| G2 tick replenishment | tick | 1 | 6 | 3307 | 3307 | 3307 | 528..528 |
| G2 tx candidate | tx | 1 | 2 | 225301 | 225301 | 225301 | 531..531 |
| G2 tick replenishment @500000 | tick | 1 | 6 | 3515 | 3515 | 3515 | 534..534 |
| G2 #6 deviation by 5 | block | 1 | 2 | 512502 | 512502 | 512502 | 537..537 |
| G2 tick replenishment @1000000 | tick | 1 | 6 | 1775 | 1775 | 1775 | 540..540 |
| G2 tick support m=1 | tick | 1 | 4 | 254019 | 254019 | 254019 | 543..543 |
| G2 tick sibling_due idle | tick | 1 | 1 | 44429 | 44429 | 44429 | 545..545 |

Per-record times are in the log (`R <idx> <kind> <expect> <got> us=<t>`).
