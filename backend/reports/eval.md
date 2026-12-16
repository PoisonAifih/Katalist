# Evaluation report

Eval set: `tests/eval_set.jsonl` (95 queries; dev=41, test=14, test2=20, test3=20).

Weights: ALPHA=0.7 BETA=0.3 GAMMA=0.3 LOW_CONF=0.5. Metrics = Top-1 / Top-5 / MRR.

## Before / after (hybrid + expand)

| split | n | design | Top-1 | Top-5 | MRR |
|---|---:|---:|---:|---:|---:|
| dev | 41 | old live (hand actions + hand items) | 0.829 | 0.854 | 0.841 |
| dev | 41 | stage 1: hand map only, no SOLVES | 0.390 | 0.732 | 0.512 |
| dev | 41 | stage 1: hand map + KBBI SOLVES + seed boost | 0.463 | 0.756 | 0.567 |
| dev | 41 | full hand map + KBBI/WordNet SOLVES | 0.341 | 0.707 | 0.473 |
| dev | 41 | trimmed hand map + WordNet + WordHoard | 0.366 | 0.683 | 0.479 |
| dev | 41 | no hand map + WordNet | 0.341 | 0.488 | 0.388 |
| dev | 41 | no hand map + WordNet + WordHoard | 0.317 | 0.463 | 0.370 |
| dev | 41 | shipped, SOLVES field off (GAMMA=0) | 0.707 | 0.878 | 0.771 |
| dev | 41 | **shipped: trimmed hand map + WordNet** | 0.659 | 0.878 | 0.737 |
| test | 14 | old live (hand actions + hand items) | 0.643 | 0.857 | 0.750 |
| test | 14 | stage 1: hand map only, no SOLVES | 0.286 | 0.786 | 0.506 |
| test | 14 | stage 1: hand map + KBBI SOLVES + seed boost | 0.357 | 0.714 | 0.502 |
| test | 14 | full hand map + KBBI/WordNet SOLVES | 0.357 | 0.643 | 0.424 |
| test | 14 | trimmed hand map + WordNet + WordHoard | 0.357 | 0.571 | 0.410 |
| test | 14 | no hand map + WordNet | 0.286 | 0.357 | 0.321 |
| test | 14 | no hand map + WordNet + WordHoard | 0.214 | 0.357 | 0.286 |
| test | 14 | shipped, SOLVES field off (GAMMA=0) | 0.714 | 0.786 | 0.750 |
| test | 14 | **shipped: trimmed hand map + WordNet** | 0.714 | 0.857 | 0.768 |
| test2 | 20 | old live (hand actions + hand items) | 1.000 | 1.000 | 1.000 |
| test2 | 20 | stage 1: hand map only, no SOLVES | 0.650 | 0.850 | 0.718 |
| test2 | 20 | stage 1: hand map + KBBI SOLVES + seed boost | 0.700 | 0.950 | 0.817 |
| test2 | 20 | full hand map + KBBI/WordNet SOLVES | 0.600 | 0.950 | 0.716 |
| test2 | 20 | trimmed hand map + WordNet + WordHoard | 0.650 | 0.800 | 0.704 |
| test2 | 20 | no hand map + WordNet | 0.350 | 0.550 | 0.427 |
| test2 | 20 | no hand map + WordNet + WordHoard | 0.450 | 0.600 | 0.497 |
| test2 | 20 | shipped, SOLVES field off (GAMMA=0) | 1.000 | 1.000 | 1.000 |
| test2 | 20 | **shipped: trimmed hand map + WordNet** | 0.950 | 1.000 | 0.975 |
| test3 | 20 | old live (hand actions + hand items) | 0.500 | 0.650 | 0.552 |
| test3 | 20 | stage 1: hand map only, no SOLVES | 0.300 | 0.500 | 0.388 |
| test3 | 20 | stage 1: hand map + KBBI SOLVES + seed boost | 0.300 | 0.550 | 0.400 |
| test3 | 20 | full hand map + KBBI/WordNet SOLVES | 0.250 | 0.600 | 0.379 |
| test3 | 20 | trimmed hand map + WordNet + WordHoard | 0.250 | 0.500 | 0.327 |
| test3 | 20 | no hand map + WordNet | 0.300 | 0.450 | 0.360 |
| test3 | 20 | no hand map + WordNet + WordHoard | 0.300 | 0.400 | 0.335 |
| test3 | 20 | shipped, SOLVES field off (GAMMA=0) | 0.500 | 0.550 | 0.512 |
| test3 | 20 | **shipped: trimmed hand map + WordNet** | 0.450 | 0.650 | 0.533 |

## Shipped design, split: dev

| method | expand | n | Top-1 | Top-5 | MRR |
|---|---:|---:|---:|---:|---:|
| tfidf | off | 41 | 0.512 | 0.829 | 0.638 |
| tfidf | on | 41 | 0.512 | 0.829 | 0.644 |
| embedding | off | 41 | 0.293 | 0.439 | 0.346 |
| embedding | on | 41 | 0.439 | 0.610 | 0.514 |
| hybrid | off | 41 | 0.561 | 0.805 | 0.658 |
| hybrid | on | 41 | 0.659 | 0.878 | 0.737 |

## Shipped design, split: test

| method | expand | n | Top-1 | Top-5 | MRR |
|---|---:|---:|---:|---:|---:|
| tfidf | off | 14 | 0.500 | 0.786 | 0.631 |
| tfidf | on | 14 | 0.571 | 0.786 | 0.667 |
| embedding | off | 14 | 0.357 | 0.500 | 0.417 |
| embedding | on | 14 | 0.429 | 0.571 | 0.488 |
| hybrid | off | 14 | 0.500 | 0.786 | 0.631 |
| hybrid | on | 14 | 0.714 | 0.857 | 0.768 |

## Shipped design, split: test2

| method | expand | n | Top-1 | Top-5 | MRR |
|---|---:|---:|---:|---:|---:|
| tfidf | off | 20 | 0.750 | 0.950 | 0.842 |
| tfidf | on | 20 | 1.000 | 1.000 | 1.000 |
| embedding | off | 20 | 0.550 | 0.650 | 0.600 |
| embedding | on | 20 | 0.600 | 0.700 | 0.642 |
| hybrid | off | 20 | 0.800 | 1.000 | 0.900 |
| hybrid | on | 20 | 0.950 | 1.000 | 0.975 |

## Shipped design, split: test3

| method | expand | n | Top-1 | Top-5 | MRR |
|---|---:|---:|---:|---:|---:|
| tfidf | off | 20 | 0.450 | 0.650 | 0.527 |
| tfidf | on | 20 | 0.550 | 0.650 | 0.592 |
| embedding | off | 20 | 0.150 | 0.400 | 0.235 |
| embedding | on | 20 | 0.300 | 0.450 | 0.338 |
| hybrid | off | 20 | 0.350 | 0.600 | 0.458 |
| hybrid | on | 20 | 0.450 | 0.650 | 0.533 |

## Top-5 hits by how the answer was reached (hybrid + expand)

| split | n | SOLVES: KBBI pattern | SOLVES: WordNet | SOLVES: WordHoard | SOLVES: hand antonym | DOES via hand map | plain definition | miss |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| dev | 41 | 6 | 2 | 0 | 7 | 7 | 14 | 5 |
| test | 14 | 1 | 1 | 0 | 2 | 2 | 6 | 2 |
| test2 | 20 | 6 | 1 | 0 | 4 | 8 | 1 | 0 |
| test3 | 20 | 2 | 2 | 0 | 3 | 1 | 5 | 7 |
| all | 95 | 15 | 6 | 0 | 16 | 18 | 26 | 14 |

## Weight grid (dev only, SOLVES_QUERY_REPEAT=6)

| ALPHA | BETA | GAMMA | Top-1 | Top-5 | MRR |
|---|---:|---:|---:|---:|---:|
| 0.6 | 0.4 | 0.0 | 0.683 | 0.854 | 0.753 |
| 0.6 | 0.4 | 0.15 | 0.683 | 0.854 | 0.745 |
| 0.6 | 0.4 | 0.3 | 0.659 | 0.854 | 0.730 |
| 0.6 | 0.4 | 0.45 | 0.659 | 0.805 | 0.710 |
| 0.6 | 0.4 | 0.6 | 0.561 | 0.780 | 0.630 |
| 0.6 | 0.4 | 0.8 | 0.463 | 0.683 | 0.533 |
| 0.6 | 0.3 | 0.0 | 0.707 | 0.878 | 0.768 |
| 0.6 | 0.3 | 0.15 | 0.707 | 0.878 | 0.768 |
| 0.6 | 0.3 | 0.3 | 0.659 | 0.878 | 0.733 |
| 0.6 | 0.3 | 0.45 | 0.659 | 0.805 | 0.708 |
| 0.6 | 0.3 | 0.6 | 0.537 | 0.780 | 0.612 |
| 0.6 | 0.3 | 0.8 | 0.463 | 0.683 | 0.531 |
| 0.7 | 0.3 | 0.0 | 0.707 | 0.878 | 0.771 |
| 0.7 | 0.3 | 0.15 | 0.683 | 0.878 | 0.753 |
| 0.7 | 0.3 | 0.3 | 0.659 | 0.878 | 0.737 |
| 0.7 | 0.3 | 0.45 | 0.610 | 0.854 | 0.695 |
| 0.7 | 0.3 | 0.6 | 0.537 | 0.756 | 0.607 |
| 0.7 | 0.3 | 0.8 | 0.463 | 0.707 | 0.535 |
| 0.5 | 0.5 | 0.0 | 0.659 | 0.829 | 0.732 |
| 0.5 | 0.5 | 0.15 | 0.659 | 0.829 | 0.722 |
| 0.5 | 0.5 | 0.3 | 0.634 | 0.829 | 0.712 |
| 0.5 | 0.5 | 0.45 | 0.610 | 0.780 | 0.679 |
| 0.5 | 0.5 | 0.6 | 0.488 | 0.805 | 0.591 |
| 0.5 | 0.5 | 0.8 | 0.415 | 0.683 | 0.504 |

## SOLVES_QUERY_REPEAT grid (dev only, ALPHA=0.7 BETA=0.3)

| repeat | GAMMA | Top-1 | Top-5 | MRR |
|---|---:|---:|---:|---:|
| 1 | 0.0 | 0.707 | 0.878 | 0.771 |
| 1 | 0.15 | 0.683 | 0.878 | 0.749 |
| 1 | 0.3 | 0.659 | 0.854 | 0.726 |
| 1 | 0.45 | 0.561 | 0.829 | 0.636 |
| 1 | 0.6 | 0.488 | 0.780 | 0.581 |
| 1 | 0.8 | 0.463 | 0.683 | 0.540 |
| 3 | 0.0 | 0.707 | 0.878 | 0.771 |
| 3 | 0.15 | 0.683 | 0.878 | 0.749 |
| 3 | 0.3 | 0.659 | 0.878 | 0.737 |
| 3 | 0.45 | 0.610 | 0.805 | 0.676 |
| 3 | 0.6 | 0.561 | 0.732 | 0.614 |
| 3 | 0.8 | 0.439 | 0.707 | 0.526 |
| 6 | 0.0 | 0.707 | 0.878 | 0.771 |
| 6 | 0.15 | 0.683 | 0.878 | 0.753 |
| 6 | 0.3 | 0.659 | 0.878 | 0.737 |
| 6 | 0.45 | 0.610 | 0.854 | 0.695 |
| 6 | 0.6 | 0.537 | 0.756 | 0.607 |
| 6 | 0.8 | 0.463 | 0.707 | 0.535 |

## Acceptance queries (top-5)

| query | expanded | low_conf | top-5 (score) |
|---|---:|---:|---:|
| keran bocor | tambal, tutup, rekat, sumbat, sambung | False | selotip pipa (0.65), sealant (0.63), penambal (0.53), patri (0.43), soket (0.42) |
| pagar kayu kusam | warna, lapis, lindung | False | cat (0.62), pelitur (0.56), pernis (0.53), ara-ara (0.45), sampang (0.40) |
| wastafel mampet | sedot, bersih, lancar, sumbat | False | penyedot wc (0.64), penyedot (0.58), sedotan (0.56), candok (0.45), majung (0.39) |
| baju robek | jahit, tambal, rekat | False | lem kain (0.83), peniti (0.70), benang (0.54), penjahit (0.52), jarum (0.50) |
| meja roboh | kencang, sambung, rekat, perkuat | False | lem kayu (0.78), siku penguat (0.57), paku (0.43), siar (0.40), sekrup (0.37) |
| pisau tumpul | - | False | batu asah (0.64), asahan (0.56), gobet (0.46), bungkal (0.46), boitan (0.46) |
| banyak nyamuk | - | False | obat nyamuk (0.67), kulopu (0.62), zodia (0.61), kelambu (0.56), nyamuk (0.44) |

## False-positive check

| query | expanded | low_conf | top-5 (score) |
|---|---:|---:|---:|
| saya lapar mau makan | - | True | aronan (0.41), jatah (0.34), pemakan (0.33), waktu (0.31), sajian (0.29) |
| lampu tidak bisa masuk fitting | - | True | semprong (0.38), pelita (0.36), lampu (0.35), bohlam (0.35), corong (0.33) |

## Dev top-1 score distribution

- top-1 correct (n=27): min 0.414, median 0.619
- top-1 wrong (n=14): median 0.569, max 0.682
- at LOW_CONF=0.5: 6/27 correct and 5/14 wrong top-1 are flagged low confidence

## Top-1 errors (30 of 95, hybrid + expand)

| split | query | rank in top-5 | got (top-3) | expected | fallback | low_conf |
|---|---:|---:|---:|---:|---:|---:|
| dev | dinding berjamur | 2 | pembersih, pemutih, sikat | karbol, kaporit, pemutih, labur | True | False |
| dev | room is too hot | miss | pentas, sepen, tebeng | kipas, pendingin | False | True |
| dev | wood fence looks faded | miss | bekerma, tara, nuga | cat, pelitur, pernis, vernis | False | True |
| dev | baut karatan susah dibuka | 4 | ampelas, cat, konservasi | WD-40, pelumas, kunci, obeng | True | False |
| dev | mur baut longgar | 3 | kunci pas, kunci inggris, baut | kunci, obeng, baut, mur | False | False |
| dev | gagang pintu copot | 2 | gerendel, obeng, ceklekan | obeng, sekrup, baut, kunci | True | False |
| dev | kayu pagar patah | 2 | lem kayu, lem, siar | lem, paku, sekrup, dempul | True | False |
| dev | lantai kotor berdebu | miss | pembersih, sikat, pemutih | sapu, pel, sabun, detergen | True | False |
| dev | noda minyak di dinding | 3 | pembersih, pemutih, sikat | sabun, detergen, sikat, karbol | True | False |
| dev | kamar mandi berjamur di sudut | 3 | pembersih, cemce, pemutih | karbol, pemutih, kaporit, sikat | True | False |
| dev | lampu mati diganti apa | 4 | sakelar, semprong, dim | bohlam, lampu | False | True |
| dev | alat buat motong kayu | miss | penyatu, pembesar, pembalik | gergaji, pahat, parang | False | False |
| dev | mau nempelin kayu pake apa | miss | papi, nyemplong, keracap | lem, paku, sekrup, lem tembak | False | False |
| dev | butuh alat nutupin lubang kayu | 5 | jara, hawu, gurdi | dempul, plamir, lem | False | True |
| test | dinding retak mau ditambal | 4 | lem, lem kayu, siar | dempul, plamir, semen, spesi | True | False |
| test | lantai basah berjamur | 2 | pembersih, pemutih, sikat | karbol, pemutih, kaporit, sapu | True | False |
| test | alat buat ngebor tembok | miss | kalkarium, benteng, rol | bor, pahat | False | True |
| test | the wooden table looks dull | miss | artikel, meja, venir | pelitur, pernis, vernis, cat | False | True |
| test2 | kabel putus | 2 | lem kayu, isolasi, siar | isolasi, selotip, lakban | True | False |
| test3 | ubin licin | 3 | pengesat, pelicin, keset | keset | False | False |
| test3 | ada kecoak | miss | kik, bekakas, penaut | insektisida | False | True |
| test3 | rayap di kayu | 2 | terap, termitisida, kerinjing | termitisida | False | True |
| test3 | kutu di kasur | 2 | pukulan, pasta, lilit kutu | pasta, insektisida | False | False |
| test3 | banyak kecoa di dapur | miss | kebumbun, dedapur, dapur | insektisida | False | True |
| test3 | meja berdebu | 3 | pengebut, cadar, kemoceng | kemoceng | False | True |
| test3 | kehujanan di jalan | miss | peluncuran, apin, jalan | payung | False | True |
| test3 | lantai basah | miss | basahan, cadai, adi | keset, pel | False | False |
| test3 | pakaian pengap | miss | penambah, pemula, pakaian | pewangi, pengharum, kapur barus | False | True |
| test3 | piring lengket | miss | pasta, benbephon, ajang | sabun, detergen, pembersih | False | True |
| test3 | lantai becek | miss | matras, tatami, kerang-kerangan | keset, pel | False | True |
