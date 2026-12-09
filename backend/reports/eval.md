# Evaluation report

Eval set: `tests/eval_set.jsonl` (55 queries; dev=41, test=14).

Index loaded once; metrics = Top-1 / Top-5 / MRR.

## Split: dev

| method | expand | n | Top-1 | Top-5 | MRR |
|---|---|---:|---:|---:|---:|
| tfidf | off | 41 | 0.195 | 0.537 | 0.317 |
| tfidf | on | 41 | 0.756 | 0.878 | 0.810 |
| embedding | off | 41 | 0.146 | 0.244 | 0.180 |
| embedding | on | 41 | 0.683 | 0.829 | 0.749 |
| hybrid | off | 41 | 0.220 | 0.439 | 0.314 |
| hybrid | on | 41 | 0.829 | 0.854 | 0.841 |

## Split: test

| method | expand | n | Top-1 | Top-5 | MRR |
|---|---|---:|---:|---:|---:|
| tfidf | off | 14 | 0.143 | 0.500 | 0.300 |
| tfidf | on | 14 | 0.643 | 0.857 | 0.750 |
| embedding | off | 14 | 0.214 | 0.286 | 0.238 |
| embedding | on | 14 | 0.571 | 0.786 | 0.655 |
| hybrid | off | 14 | 0.143 | 0.429 | 0.262 |
| hybrid | on | 14 | 0.643 | 0.857 | 0.732 |

Hybrid+expand Top-5 (0.854) > tfidf no-expand (0.537) on dev.

Hybrid+expand Top-5 (0.857) > tfidf no-expand (0.500) on test.
