# Evaluation report

Eval set: `tests/eval_set.jsonl` (75 queries; dev=41, test=14, test2=20).

Index loaded once; metrics = Top-1 / Top-5 / MRR.

## Split: dev

| method | expand | n | Top-1 | Top-5 | MRR |
|---|---|---:|---:|---:|---:|
| tfidf | off | 41 | 0.195 | 0.537 | 0.317 |
| tfidf | on | 41 | 0.732 | 0.878 | 0.798 |
| embedding | off | 41 | 0.146 | 0.244 | 0.180 |
| embedding | on | 41 | 0.659 | 0.805 | 0.724 |
| hybrid | off | 41 | 0.220 | 0.439 | 0.310 |
| hybrid | on | 41 | 0.805 | 0.854 | 0.829 |

## Split: test

| method | expand | n | Top-1 | Top-5 | MRR |
|---|---|---:|---:|---:|---:|
| tfidf | off | 14 | 0.143 | 0.500 | 0.300 |
| tfidf | on | 14 | 0.643 | 0.857 | 0.750 |
| embedding | off | 14 | 0.214 | 0.286 | 0.238 |
| embedding | on | 14 | 0.571 | 0.786 | 0.649 |
| hybrid | off | 14 | 0.143 | 0.429 | 0.274 |
| hybrid | on | 14 | 0.643 | 0.857 | 0.729 |

## Split: test2

| method | expand | n | Top-1 | Top-5 | MRR |
|---|---|---:|---:|---:|---:|
| tfidf | off | 20 | 0.200 | 0.800 | 0.422 |
| tfidf | on | 20 | 0.200 | 0.800 | 0.422 |
| embedding | off | 20 | 0.150 | 0.300 | 0.200 |
| embedding | on | 20 | 0.150 | 0.300 | 0.200 |
| hybrid | off | 20 | 0.200 | 0.500 | 0.325 |
| hybrid | on | 20 | 0.200 | 0.500 | 0.325 |

Hybrid+expand Top-5 (0.854) > tfidf no-expand (0.537) on dev.

Hybrid+expand Top-5 (0.857) > tfidf no-expand (0.500) on test.

Hybrid+expand Top-5 (0.500) <= tfidf no-expand (0.800) on test2.
