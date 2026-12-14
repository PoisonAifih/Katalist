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
| dev | 41 | shipped, SOLVES field off (GAMMA=0) | 0.341 | 0.634 | 0.437 |
| dev | 41 | **shipped: trimmed hand map + WordNet** | 0.341 | 0.756 | 0.493 |
| test | 14 | old live (hand actions + hand items) | 0.643 | 0.857 | 0.750 |
| test | 14 | stage 1: hand map only, no SOLVES | 0.286 | 0.786 | 0.506 |
| test | 14 | stage 1: hand map + KBBI SOLVES + seed boost | 0.357 | 0.714 | 0.502 |
| test | 14 | full hand map + KBBI/WordNet SOLVES | 0.357 | 0.643 | 0.424 |
| test | 14 | trimmed hand map + WordNet + WordHoard | 0.357 | 0.571 | 0.410 |
| test | 14 | no hand map + WordNet | 0.286 | 0.357 | 0.321 |
| test | 14 | no hand map + WordNet + WordHoard | 0.214 | 0.357 | 0.286 |
| test | 14 | shipped, SOLVES field off (GAMMA=0) | 0.357 | 0.500 | 0.389 |
| test | 14 | **shipped: trimmed hand map + WordNet** | 0.357 | 0.643 | 0.433 |
| test2 | 20 | old live (hand actions + hand items) | 1.000 | 1.000 | 1.000 |
| test2 | 20 | stage 1: hand map only, no SOLVES | 0.650 | 0.850 | 0.718 |
| test2 | 20 | stage 1: hand map + KBBI SOLVES + seed boost | 0.700 | 0.950 | 0.817 |
| test2 | 20 | full hand map + KBBI/WordNet SOLVES | 0.600 | 0.950 | 0.716 |
| test2 | 20 | trimmed hand map + WordNet + WordHoard | 0.650 | 0.800 | 0.704 |
| test2 | 20 | no hand map + WordNet | 0.350 | 0.550 | 0.427 |
| test2 | 20 | no hand map + WordNet + WordHoard | 0.450 | 0.600 | 0.497 |
| test2 | 20 | shipped, SOLVES field off (GAMMA=0) | 0.650 | 0.750 | 0.688 |
| test2 | 20 | **shipped: trimmed hand map + WordNet** | 0.700 | 0.950 | 0.766 |
| test3 | 20 | old live (hand actions + hand items) | 0.500 | 0.650 | 0.552 |
| test3 | 20 | stage 1: hand map only, no SOLVES | 0.300 | 0.500 | 0.388 |
| test3 | 20 | stage 1: hand map + KBBI SOLVES + seed boost | 0.300 | 0.550 | 0.400 |
| test3 | 20 | full hand map + KBBI/WordNet SOLVES | 0.250 | 0.600 | 0.379 |
| test3 | 20 | trimmed hand map + WordNet + WordHoard | 0.250 | 0.500 | 0.327 |
| test3 | 20 | no hand map + WordNet | 0.300 | 0.450 | 0.360 |
| test3 | 20 | no hand map + WordNet + WordHoard | 0.300 | 0.400 | 0.335 |
| test3 | 20 | shipped, SOLVES field off (GAMMA=0) | 0.200 | 0.450 | 0.285 |
| test3 | 20 | **shipped: trimmed hand map + WordNet** | 0.250 | 0.600 | 0.379 |

## Shipped design, split: dev

| method | expand | n | Top-1 | Top-5 | MRR |
|---|---:|---:|---:|---:|---:|
| tfidf | off | 41 | 0.146 | 0.439 | 0.266 |
| tfidf | on | 41 | 0.244 | 0.610 | 0.374 |
| embedding | off | 41 | 0.073 | 0.146 | 0.096 |
| embedding | on | 41 | 0.122 | 0.220 | 0.154 |
| hybrid | off | 41 | 0.341 | 0.512 | 0.393 |
| hybrid | on | 41 | 0.341 | 0.756 | 0.493 |

## Shipped design, split: test

| method | expand | n | Top-1 | Top-5 | MRR |
|---|---:|---:|---:|---:|---:|
| tfidf | off | 14 | 0.143 | 0.286 | 0.196 |
| tfidf | on | 14 | 0.214 | 0.643 | 0.356 |
| embedding | off | 14 | 0.286 | 0.286 | 0.286 |
| embedding | on | 14 | 0.214 | 0.357 | 0.286 |
| hybrid | off | 14 | 0.357 | 0.357 | 0.357 |
| hybrid | on | 14 | 0.357 | 0.643 | 0.433 |

## Shipped design, split: test2

| method | expand | n | Top-1 | Top-5 | MRR |
|---|---:|---:|---:|---:|---:|
| tfidf | off | 20 | 0.500 | 0.600 | 0.522 |
| tfidf | on | 20 | 0.750 | 0.900 | 0.808 |
| embedding | off | 20 | 0.150 | 0.200 | 0.175 |
| embedding | on | 20 | 0.150 | 0.200 | 0.175 |
| hybrid | off | 20 | 0.500 | 0.600 | 0.533 |
| hybrid | on | 20 | 0.700 | 0.950 | 0.766 |

## Shipped design, split: test3

| method | expand | n | Top-1 | Top-5 | MRR |
|---|---:|---:|---:|---:|---:|
| tfidf | off | 20 | 0.250 | 0.450 | 0.325 |
| tfidf | on | 20 | 0.250 | 0.500 | 0.335 |
| embedding | off | 20 | 0.050 | 0.150 | 0.075 |
| embedding | on | 20 | 0.050 | 0.250 | 0.095 |
| hybrid | off | 20 | 0.300 | 0.500 | 0.383 |
| hybrid | on | 20 | 0.250 | 0.600 | 0.379 |

## Top-5 hits by how the answer was reached (hybrid + expand)

| split | n | SOLVES: KBBI pattern | SOLVES: WordNet | SOLVES: WordHoard | SOLVES: hand antonym | DOES via hand map | plain definition | miss |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| dev | 41 | 5 | 2 | 0 | 10 | 8 | 6 | 10 |
| test | 14 | 1 | 1 | 0 | 3 | 2 | 2 | 5 |
| test2 | 20 | 6 | 1 | 0 | 4 | 8 | 0 | 1 |
| test3 | 20 | 3 | 3 | 0 | 3 | 1 | 2 | 8 |
| all | 95 | 15 | 7 | 0 | 20 | 19 | 10 | 24 |

## Weight grid (dev only, SOLVES_QUERY_REPEAT=6)

| ALPHA | BETA | GAMMA | Top-1 | Top-5 | MRR |
|---|---:|---:|---:|---:|---:|
| 0.6 | 0.4 | 0.0 | 0.268 | 0.537 | 0.358 |
| 0.6 | 0.4 | 0.15 | 0.341 | 0.512 | 0.400 |
| 0.6 | 0.4 | 0.3 | 0.366 | 0.610 | 0.445 |
| 0.6 | 0.4 | 0.45 | 0.366 | 0.610 | 0.439 |
| 0.6 | 0.4 | 0.6 | 0.341 | 0.585 | 0.418 |
| 0.6 | 0.4 | 0.8 | 0.317 | 0.537 | 0.385 |
| 0.6 | 0.3 | 0.0 | 0.341 | 0.610 | 0.424 |
| 0.6 | 0.3 | 0.15 | 0.366 | 0.659 | 0.450 |
| 0.6 | 0.3 | 0.3 | 0.341 | 0.732 | 0.470 |
| 0.6 | 0.3 | 0.45 | 0.317 | 0.659 | 0.421 |
| 0.6 | 0.3 | 0.6 | 0.317 | 0.610 | 0.407 |
| 0.6 | 0.3 | 0.8 | 0.293 | 0.512 | 0.361 |
| 0.7 | 0.3 | 0.0 | 0.341 | 0.634 | 0.437 |
| 0.7 | 0.3 | 0.15 | 0.341 | 0.610 | 0.441 |
| 0.7 | 0.3 | 0.3 | 0.341 | 0.756 | 0.493 |
| 0.7 | 0.3 | 0.45 | 0.341 | 0.732 | 0.465 |
| 0.7 | 0.3 | 0.6 | 0.317 | 0.634 | 0.421 |
| 0.7 | 0.3 | 0.8 | 0.293 | 0.537 | 0.373 |
| 0.5 | 0.5 | 0.0 | 0.244 | 0.463 | 0.324 |
| 0.5 | 0.5 | 0.15 | 0.317 | 0.439 | 0.360 |
| 0.5 | 0.5 | 0.3 | 0.317 | 0.537 | 0.383 |
| 0.5 | 0.5 | 0.45 | 0.317 | 0.561 | 0.399 |
| 0.5 | 0.5 | 0.6 | 0.293 | 0.561 | 0.387 |
| 0.5 | 0.5 | 0.8 | 0.293 | 0.512 | 0.367 |

## SOLVES_QUERY_REPEAT grid (dev only, ALPHA=0.7 BETA=0.3)

| repeat | GAMMA | Top-1 | Top-5 | MRR |
|---|---:|---:|---:|---:|
| 1 | 0.0 | 0.341 | 0.634 | 0.437 |
| 1 | 0.15 | 0.268 | 0.659 | 0.418 |
| 1 | 0.3 | 0.268 | 0.683 | 0.409 |
| 1 | 0.45 | 0.268 | 0.634 | 0.403 |
| 1 | 0.6 | 0.244 | 0.610 | 0.369 |
| 1 | 0.8 | 0.195 | 0.488 | 0.312 |
| 3 | 0.0 | 0.341 | 0.634 | 0.437 |
| 3 | 0.15 | 0.341 | 0.659 | 0.454 |
| 3 | 0.3 | 0.341 | 0.732 | 0.481 |
| 3 | 0.45 | 0.341 | 0.659 | 0.446 |
| 3 | 0.6 | 0.317 | 0.585 | 0.410 |
| 3 | 0.8 | 0.293 | 0.512 | 0.367 |
| 6 | 0.0 | 0.341 | 0.634 | 0.437 |
| 6 | 0.15 | 0.341 | 0.610 | 0.441 |
| 6 | 0.3 | 0.341 | 0.756 | 0.493 |
| 6 | 0.45 | 0.341 | 0.732 | 0.465 |
| 6 | 0.6 | 0.317 | 0.634 | 0.421 |
| 6 | 0.8 | 0.293 | 0.537 | 0.373 |

## Acceptance queries (top-5)

| query | expanded | low_conf | top-5 (score) |
|---|---:|---:|---:|
| keran bocor | tambal, tutup, rekat, sumbat, sambung | False | selotip pipa (0.65), sealant (0.63), penambal (0.53), patri (0.43), soket (0.42) |
| pagar kayu kusam | warna, lapis, lindung | True | ara-ara (0.45), sampang (0.40), kubu (0.40), turus (0.38), cat (0.37) |
| wastafel mampet | sedot, bersih, lancar, sumbat | False | penyedot wc (0.64), penyedot (0.58), sedotan (0.56), candok (0.45), majung (0.39) |
| baju robek | jahit, tambal, rekat | False | lem kain (0.58), penjahit (0.52), penambal (0.49), peniti (0.45), kaus (0.35) |
| meja roboh | kencang, sambung, rekat, perkuat | False | lem kayu (0.53), siar (0.40), serombong (0.35), penyambung (0.33), penaut (0.32) |
| pisau tumpul | - | False | batu asah (0.64), asahan (0.56), gobet (0.46), bungkal (0.46), boitan (0.46) |
| banyak nyamuk | - | False | obat nyamuk (0.67), kulopu (0.62), zodia (0.61), kelambu (0.56), nyamuk (0.44) |

## False-positive check

| query | expanded | low_conf | top-5 (score) |
|---|---:|---:|---:|
| saya lapar mau makan | - | True | aronan (0.41), jatah (0.34), pemakan (0.33), waktu (0.31), sajian (0.29) |
| lampu tidak bisa masuk fitting | - | True | semprong (0.38), pelita (0.36), lampu (0.36), bohlam (0.35), corong (0.33) |

## Dev top-1 score distribution

- top-1 correct (n=14): min 0.427, median 0.625
- top-1 wrong (n=27): median 0.451, max 0.698
- at LOW_CONF=0.5: 3/14 correct and 19/27 wrong top-1 are flagged low confidence
