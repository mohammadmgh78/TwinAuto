# P08 case 1: call centre where customers hang up; two errors; two runs per approach (Haiku 5.5, 2026-11-25)

## Problem

Three agents, Premium and Standard customers, 16 half-hour periods a day, days 1–15 for building, 16–30 held out.

| | Truth | Documents (the two errors) |
|---|---|---|
| Arrivals | Poisson, rate per type and period | same (correct) |
| Service | lognormal, mean 3, CV 0.5 | same (correct) |
| Patience | Weibull, shape 2.5, mean 10 min Premium, 4 min Standard | **one Weibull for both types** (input-model error) |
| Rule | Standard first once it has waited c; c = 2 min if a Standard customer hung up in the last 10 min, else 5 | **c = 5 always** (logic error) |

Outputs per period: y1, y2 mean wait of served Premium / Standard; y3, y4 share of Premium / Standard who hung up.

## Checks before any agent (harness models, same test)

| Model | Logic mismatches | Tests rejected (of 32) |
|---|---|---|
| true | 0 | 0 |
| logic error only | 356 | 24 |
| patience error only | 0 | 25 |
| both (the documents) | 356 | 14 |

Two earlier designs were dropped at this stage: exponential patience (0–1 of 32 rejected for Weibull shapes 2.5, 4, 6)
and exponential service (3 of 32). Patience is always simulated in the output tests (8 configurations of arrivals and
service x 4 outputs = 32 tests), because what the history shows of patience depends on the rest of the trajectory.
Step replay fixes it to what happened (who hung up and when), which is valid within one step.

## Files

`summary.md` (results and how the runs went), `results.md` / `results.csv` (tokens, cost, time, accuracy for every step),
`figures/`, `P08_L1_*/steps.json` (every step in order), `files_summary.json`. Code: `experiments/method_p08/`.
