# Evaluation report

Eval set: `tests/eval_set.jsonl` (95 queries; dev=41, test=14, test2=20, test3=20).

Weights: ALPHA=0.7 BETA=0.3 GAMMA=0.15 LOW_CONF=0.45. Metrics = Top-1 / Top-5 / MRR.

## Before / after (hybrid + expand)

| split | n | design | Top-1 | Top-5 | MRR |
|---|---:|---:|---:|---:|---:|
| dev | 41 | old live (actions+items) | 0.829 | 0.854 | 0.841 |
| dev | 41 | actions only (no items, no SOLVES) | 0.390 | 0.732 | 0.512 |
| dev | 41 | new (actions + item-side SOLVES/DOES) | 0.463 | 0.756 | 0.567 |
| test | 14 | old live (actions+items) | 0.643 | 0.857 | 0.750 |
| test | 14 | actions only (no items, no SOLVES) | 0.286 | 0.786 | 0.506 |
| test | 14 | new (actions + item-side SOLVES/DOES) | 0.357 | 0.714 | 0.502 |
| test2 | 20 | old live (actions+items) | 1.000 | 1.000 | 1.000 |
| test2 | 20 | actions only (no items, no SOLVES) | 0.650 | 0.850 | 0.718 |
| test2 | 20 | new (actions + item-side SOLVES/DOES) | 0.700 | 0.950 | 0.817 |
| test3 | 20 | old live (actions+items) | 0.500 | 0.650 | 0.552 |
| test3 | 20 | actions only (no items, no SOLVES) | 0.300 | 0.500 | 0.388 |
| test3 | 20 | new (actions + item-side SOLVES/DOES) | 0.300 | 0.550 | 0.400 |

## New design, split: dev

| method | expand | n | Top-1 | Top-5 | MRR |
|---|---:|---:|---:|---:|---:|
| tfidf | off | 41 | 0.220 | 0.537 | 0.337 |
| tfidf | on | 41 | 0.341 | 0.829 | 0.509 |
| embedding | off | 41 | 0.146 | 0.244 | 0.180 |
| embedding | on | 41 | 0.195 | 0.341 | 0.252 |
| hybrid | off | 41 | 0.220 | 0.537 | 0.354 |
| hybrid | on | 41 | 0.463 | 0.756 | 0.567 |

## New design, split: test

| method | expand | n | Top-1 | Top-5 | MRR |
|---|---:|---:|---:|---:|---:|
| tfidf | off | 14 | 0.214 | 0.500 | 0.336 |
| tfidf | on | 14 | 0.214 | 0.857 | 0.469 |
| embedding | off | 14 | 0.143 | 0.286 | 0.202 |
| embedding | on | 14 | 0.143 | 0.429 | 0.256 |
| hybrid | off | 14 | 0.214 | 0.571 | 0.360 |
| hybrid | on | 14 | 0.357 | 0.714 | 0.502 |

## New design, split: test2

| method | expand | n | Top-1 | Top-5 | MRR |
|---|---:|---:|---:|---:|---:|
| tfidf | off | 20 | 0.200 | 0.750 | 0.414 |
| tfidf | on | 20 | 0.700 | 0.950 | 0.810 |
| embedding | off | 20 | 0.150 | 0.300 | 0.200 |
| embedding | on | 20 | 0.200 | 0.350 | 0.243 |
| hybrid | off | 20 | 0.200 | 0.550 | 0.367 |
| hybrid | on | 20 | 0.700 | 0.950 | 0.817 |

## New design, split: test3

| method | expand | n | Top-1 | Top-5 | MRR |
|---|---:|---:|---:|---:|---:|
| tfidf | off | 20 | 0.050 | 0.500 | 0.263 |
| tfidf | on | 20 | 0.250 | 0.550 | 0.367 |
| embedding | off | 20 | 0.050 | 0.200 | 0.092 |
| embedding | on | 20 | 0.100 | 0.350 | 0.181 |
| hybrid | off | 20 | 0.100 | 0.450 | 0.267 |
| hybrid | on | 20 | 0.300 | 0.550 | 0.400 |

## Top-5 hits by how the answer was reached (hybrid + expand)

| split | n | via SOLVES | via DOES | plain definition | miss |
|---|---:|---:|---:|---:|---:|
| dev | 41 | 15 | 8 | 8 | 10 |
| test | 14 | 5 | 2 | 3 | 4 |
| test2 | 20 | 11 | 8 | 0 | 1 |
| test3 | 20 | 7 | 1 | 3 | 9 |
| all | 95 | 38 | 19 | 14 | 24 |

## Weight grid (dev only, SOLVES_QUERY_REPEAT=6)

| ALPHA | BETA | GAMMA | Top-1 | Top-5 | MRR |
|---|---:|---:|---:|---:|---:|
| 0.6 | 0.4 | 0.0 | 0.366 | 0.659 | 0.476 |
| 0.6 | 0.4 | 0.15 | 0.439 | 0.732 | 0.548 |
| 0.6 | 0.4 | 0.3 | 0.439 | 0.707 | 0.545 |
| 0.6 | 0.4 | 0.45 | 0.415 | 0.683 | 0.526 |
| 0.6 | 0.4 | 0.6 | 0.415 | 0.659 | 0.516 |
| 0.6 | 0.4 | 0.8 | 0.390 | 0.659 | 0.491 |
| 0.6 | 0.3 | 0.0 | 0.390 | 0.707 | 0.509 |
| 0.6 | 0.3 | 0.15 | 0.463 | 0.732 | 0.570 |
| 0.6 | 0.3 | 0.3 | 0.439 | 0.732 | 0.552 |
| 0.6 | 0.3 | 0.45 | 0.439 | 0.707 | 0.543 |
| 0.6 | 0.3 | 0.6 | 0.415 | 0.683 | 0.517 |
| 0.6 | 0.3 | 0.8 | 0.390 | 0.659 | 0.491 |
| 0.7 | 0.3 | 0.0 | 0.390 | 0.732 | 0.512 |
| 0.7 | 0.3 | 0.15 | 0.463 | 0.756 | 0.567 |
| 0.7 | 0.3 | 0.3 | 0.463 | 0.732 | 0.564 |
| 0.7 | 0.3 | 0.45 | 0.439 | 0.683 | 0.535 |
| 0.7 | 0.3 | 0.6 | 0.415 | 0.659 | 0.518 |
| 0.7 | 0.3 | 0.8 | 0.390 | 0.634 | 0.486 |
| 0.5 | 0.5 | 0.0 | 0.341 | 0.585 | 0.438 |
| 0.5 | 0.5 | 0.15 | 0.439 | 0.683 | 0.521 |
| 0.5 | 0.5 | 0.3 | 0.415 | 0.707 | 0.526 |
| 0.5 | 0.5 | 0.45 | 0.390 | 0.683 | 0.507 |
| 0.5 | 0.5 | 0.6 | 0.390 | 0.659 | 0.495 |
| 0.5 | 0.5 | 0.8 | 0.390 | 0.634 | 0.479 |

## SOLVES_QUERY_REPEAT grid (dev only, ALPHA=0.7 BETA=0.3)

| repeat | GAMMA | Top-1 | Top-5 | MRR |
|---|---:|---:|---:|---:|
| 1 | 0.0 | 0.390 | 0.732 | 0.512 |
| 1 | 0.15 | 0.415 | 0.732 | 0.521 |
| 1 | 0.3 | 0.366 | 0.707 | 0.498 |
| 1 | 0.45 | 0.366 | 0.683 | 0.494 |
| 1 | 0.6 | 0.366 | 0.659 | 0.484 |
| 1 | 0.8 | 0.341 | 0.561 | 0.426 |
| 3 | 0.0 | 0.390 | 0.732 | 0.512 |
| 3 | 0.15 | 0.463 | 0.732 | 0.560 |
| 3 | 0.3 | 0.439 | 0.707 | 0.548 |
| 3 | 0.45 | 0.439 | 0.659 | 0.535 |
| 3 | 0.6 | 0.415 | 0.659 | 0.517 |
| 3 | 0.8 | 0.390 | 0.634 | 0.488 |
| 6 | 0.0 | 0.390 | 0.732 | 0.512 |
| 6 | 0.15 | 0.463 | 0.756 | 0.567 |
| 6 | 0.3 | 0.463 | 0.732 | 0.564 |
| 6 | 0.45 | 0.439 | 0.683 | 0.535 |
| 6 | 0.6 | 0.415 | 0.659 | 0.518 |
| 6 | 0.8 | 0.390 | 0.634 | 0.486 |

## Acceptance queries (top-5)

| query | expanded | low_conf | top-5 (score) |
|---|---:|---:|---:|
| keran bocor | tambal, tutup, rekat, sumbat, sambung | False | selotip pipa (0.53), sealant (0.52), penambal (0.50), patri (0.49), lem (0.48) |
| pagar kayu kusam | warna, lapis, lindung | True | cat (0.43), ara-ara (0.41), kubu (0.40), turus (0.38), beremban (0.36) |
| wastafel mampet | sedot, bersih, lancar, sumbat | False | penyedot wc (0.57), penyedot (0.50), sedotan (0.49), sumbat (0.45), wastafel (0.42) |
| baju robek | jahit, tambal, rekat | False | lem kain (0.57), penjahit (0.48), peniti (0.46), penambal (0.43), lakban (0.39) |
| meja roboh | kencang, sambung, rekat, perkuat | True | lem kayu (0.44), siar (0.36), meja (0.36), siku penguat (0.34), perekat (0.34) |
| pisau tumpul | asah, tajam | False | batu asah (0.75), asahan (0.72), boitan (0.55), bungkal (0.53), mata (0.47) |
| banyak nyamuk | usir, basmi | False | obat nyamuk (0.61), kulopu (0.55), kapur semut (0.50), kelambu (0.48), zodia (0.43) |

## False-positive check

| query | expanded | low_conf | top-5 (score) |
|---|---:|---:|---:|
| saya lapar mau makan | - | True | aronan (0.41), jatah (0.34), pemakan (0.33), waktu (0.31), serbet (0.29) |
| lampu tidak bisa masuk fitting | - | False | lampu (0.69), bohlam (0.43), senter (0.39), semprong (0.37), sakelar (0.36) |

## Dev top-1 score distribution

- top-1 correct (n=19): min 0.433, median 0.537
- top-1 wrong (n=22): median 0.475, max 0.676
- at LOW_CONF=0.45: 1/19 correct and 10/22 wrong top-1 are flagged low confidence
