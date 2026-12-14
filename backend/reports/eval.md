# Evaluation report

Eval set: `tests/eval_set.jsonl` (95 queries; dev=41, test=14, test2=20, test3=20).

EXPANSION_SOURCE=hand+antonym

Index loaded once; metrics = Top-1 / Top-5 / MRR.

## Split: dev

| method | expand | n | Top-1 | Top-5 | MRR |
|---|---|---:|---:|---:|---:|
| tfidf | off | 41 | 0.220 | 0.537 | 0.337 |
| tfidf | on | 41 | 0.756 | 0.878 | 0.810 |
| embedding | off | 41 | 0.146 | 0.244 | 0.180 |
| embedding | on | 41 | 0.683 | 0.805 | 0.744 |
| hybrid | off | 41 | 0.220 | 0.463 | 0.319 |
| hybrid | on | 41 | 0.829 | 0.854 | 0.841 |

## Split: test

| method | expand | n | Top-1 | Top-5 | MRR |
|---|---|---:|---:|---:|---:|
| tfidf | off | 14 | 0.214 | 0.500 | 0.336 |
| tfidf | on | 14 | 0.643 | 0.857 | 0.750 |
| embedding | off | 14 | 0.143 | 0.286 | 0.202 |
| embedding | on | 14 | 0.500 | 0.786 | 0.619 |
| hybrid | off | 14 | 0.143 | 0.500 | 0.300 |
| hybrid | on | 14 | 0.643 | 0.857 | 0.750 |

## Split: test2

| method | expand | n | Top-1 | Top-5 | MRR |
|---|---|---:|---:|---:|---:|
| tfidf | off | 20 | 0.200 | 0.750 | 0.414 |
| tfidf | on | 20 | 1.000 | 1.000 | 1.000 |
| embedding | off | 20 | 0.150 | 0.300 | 0.200 |
| embedding | on | 20 | 0.950 | 0.950 | 0.950 |
| hybrid | off | 20 | 0.200 | 0.500 | 0.318 |
| hybrid | on | 20 | 1.000 | 1.000 | 1.000 |

## Split: test3

| method | expand | n | Top-1 | Top-5 | MRR |
|---|---|---:|---:|---:|---:|
| tfidf | off | 20 | 0.050 | 0.500 | 0.263 |
| tfidf | on | 20 | 0.500 | 0.750 | 0.589 |
| embedding | off | 20 | 0.050 | 0.200 | 0.092 |
| embedding | on | 20 | 0.350 | 0.500 | 0.396 |
| hybrid | off | 20 | 0.100 | 0.350 | 0.225 |
| hybrid | on | 20 | 0.500 | 0.650 | 0.552 |

## Expansion source (hybrid + expand)

## Sources: dev

| source | n | Top-1 | Top-5 | MRR |
|---|---:|---:|---:|---:|
| hand | 41 | 0.829 | 0.854 | 0.841 |
| auto | 41 | 0.317 | 0.561 | 0.394 |
| both | 41 | 0.829 | 0.854 | 0.841 |
| hand+antonym | 41 | 0.829 | 0.854 | 0.841 |

## Sources: test

| source | n | Top-1 | Top-5 | MRR |
|---|---:|---:|---:|---:|
| hand | 14 | 0.643 | 0.857 | 0.750 |
| auto | 14 | 0.286 | 0.429 | 0.339 |
| both | 14 | 0.643 | 0.857 | 0.750 |
| hand+antonym | 14 | 0.643 | 0.857 | 0.750 |

## Sources: test2

| source | n | Top-1 | Top-5 | MRR |
|---|---:|---:|---:|---:|
| hand | 20 | 1.000 | 1.000 | 1.000 |
| auto | 20 | 0.450 | 0.550 | 0.472 |
| both | 20 | 1.000 | 1.000 | 1.000 |
| hand+antonym | 20 | 1.000 | 1.000 | 1.000 |

## Sources: test3

| source | n | Top-1 | Top-5 | MRR |
|---|---:|---:|---:|---:|
| hand | 20 | 0.450 | 0.550 | 0.500 |
| auto | 20 | 0.400 | 0.550 | 0.467 |
| both | 20 | 0.550 | 0.650 | 0.592 |
| hand+antonym | 20 | 0.500 | 0.650 | 0.552 |

Hybrid+expand Top-5 (0.854) > tfidf no-expand (0.537) on dev.

Hybrid+expand Top-5 (0.857) > tfidf no-expand (0.500) on test.

Hybrid+expand Top-5 (1.000) > tfidf no-expand (0.750) on test2.

Hybrid+expand Top-5 (0.650) > tfidf no-expand (0.500) on test3.
