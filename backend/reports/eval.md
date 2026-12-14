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
| dev | 41 | shipped, SOLVES field off (GAMMA=0) | 0.683 | 0.878 | 0.759 |
| dev | 41 | **shipped: trimmed hand map + WordNet** | 0.634 | 0.878 | 0.724 |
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
| tfidf | off | 41 | 0.512 | 0.829 | 0.634 |
| tfidf | on | 41 | 0.512 | 0.829 | 0.640 |
| embedding | off | 41 | 0.293 | 0.439 | 0.346 |
| embedding | on | 41 | 0.439 | 0.610 | 0.514 |
| hybrid | off | 41 | 0.537 | 0.805 | 0.646 |
| hybrid | on | 41 | 0.634 | 0.878 | 0.724 |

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
| 0.6 | 0.4 | 0.0 | 0.659 | 0.854 | 0.741 |
| 0.6 | 0.4 | 0.15 | 0.659 | 0.854 | 0.733 |
| 0.6 | 0.4 | 0.3 | 0.634 | 0.854 | 0.718 |
| 0.6 | 0.4 | 0.45 | 0.634 | 0.805 | 0.698 |
| 0.6 | 0.4 | 0.6 | 0.537 | 0.780 | 0.618 |
| 0.6 | 0.4 | 0.8 | 0.439 | 0.683 | 0.521 |
| 0.6 | 0.3 | 0.0 | 0.683 | 0.878 | 0.756 |
| 0.6 | 0.3 | 0.15 | 0.683 | 0.878 | 0.756 |
| 0.6 | 0.3 | 0.3 | 0.634 | 0.878 | 0.721 |
| 0.6 | 0.3 | 0.45 | 0.634 | 0.805 | 0.696 |
| 0.6 | 0.3 | 0.6 | 0.512 | 0.780 | 0.600 |
| 0.6 | 0.3 | 0.8 | 0.439 | 0.683 | 0.519 |
| 0.7 | 0.3 | 0.0 | 0.683 | 0.878 | 0.759 |
| 0.7 | 0.3 | 0.15 | 0.659 | 0.878 | 0.741 |
| 0.7 | 0.3 | 0.3 | 0.634 | 0.878 | 0.724 |
| 0.7 | 0.3 | 0.45 | 0.585 | 0.854 | 0.683 |
| 0.7 | 0.3 | 0.6 | 0.512 | 0.756 | 0.595 |
| 0.7 | 0.3 | 0.8 | 0.439 | 0.707 | 0.523 |
| 0.5 | 0.5 | 0.0 | 0.659 | 0.829 | 0.732 |
| 0.5 | 0.5 | 0.15 | 0.659 | 0.829 | 0.722 |
| 0.5 | 0.5 | 0.3 | 0.634 | 0.829 | 0.712 |
| 0.5 | 0.5 | 0.45 | 0.610 | 0.780 | 0.679 |
| 0.5 | 0.5 | 0.6 | 0.488 | 0.805 | 0.591 |
| 0.5 | 0.5 | 0.8 | 0.415 | 0.683 | 0.504 |

## SOLVES_QUERY_REPEAT grid (dev only, ALPHA=0.7 BETA=0.3)

| repeat | GAMMA | Top-1 | Top-5 | MRR |
|---|---:|---:|---:|---:|
| 1 | 0.0 | 0.683 | 0.878 | 0.759 |
| 1 | 0.15 | 0.659 | 0.878 | 0.737 |
| 1 | 0.3 | 0.634 | 0.854 | 0.714 |
| 1 | 0.45 | 0.537 | 0.829 | 0.624 |
| 1 | 0.6 | 0.463 | 0.780 | 0.569 |
| 1 | 0.8 | 0.439 | 0.683 | 0.528 |
| 3 | 0.0 | 0.683 | 0.878 | 0.759 |
| 3 | 0.15 | 0.659 | 0.878 | 0.737 |
| 3 | 0.3 | 0.634 | 0.878 | 0.724 |
| 3 | 0.45 | 0.585 | 0.805 | 0.663 |
| 3 | 0.6 | 0.537 | 0.732 | 0.602 |
| 3 | 0.8 | 0.415 | 0.707 | 0.513 |
| 6 | 0.0 | 0.683 | 0.878 | 0.759 |
| 6 | 0.15 | 0.659 | 0.878 | 0.741 |
| 6 | 0.3 | 0.634 | 0.878 | 0.724 |
| 6 | 0.45 | 0.585 | 0.854 | 0.683 |
| 6 | 0.6 | 0.512 | 0.756 | 0.595 |
| 6 | 0.8 | 0.439 | 0.707 | 0.523 |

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

- top-1 correct (n=26): min 0.414, median 0.625
- top-1 wrong (n=15): median 0.534, max 0.682
- at LOW_CONF=0.5: 5/26 correct and 5/15 wrong top-1 are flagged low confidence
