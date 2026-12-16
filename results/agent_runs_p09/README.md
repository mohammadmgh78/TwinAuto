# P09 case 1: help desk where a back-office agent helps on the phones; two errors; two runs per approach (Haiku 5.5, 2026-11-26)

## Problem

Three agents, one queue, 16 half-hour periods a day, days 1–15 for building, 16–30 held out. Agents 1 and 2 always
answer the phones; Agent 3 does back-office work and joins the phones when a call arrives and leaves 4 or more waiting.

| | Truth | Documents (the two errors) |
|---|---|---|
| Arrivals | Poisson, rate per period (0.30 to 0.75 per min) | same (correct) |
| Service | lognormal, CV 0.5; **mean 3 for Agents 1 and 2, mean 6 for Agent 3** | **one lognormal for all agents** (input-model error) |
| Agent 3 after a call with nobody waiting | **stays on the phones for 10 minutes**, then goes back | **goes back at once** (logic error) |

Outputs per period: y1 mean wait; y2 share of calls answered by Agent 3; y3 share waiting more than 2 min; y4 time-average
number waiting. Service is recorded per agent (the requirements of each agent's calls, in order).

## Checks before any agent (harness models, same test)

| Model | Logic mismatches | Tests rejected (of 12) |
|---|---|---|
| true | 0 | 0 |
| logic error only | 133 | 7 |
| service error only | 0 | 2 |
| both (the documents) | 133 | 11 |

The first design (stay 5 minutes, Agent 3 mean 4.5) was too weak (service error 2 of 12, logic error 5 of 12; history
not used for the runs) and was strengthened to 10 minutes and mean 6 before any agent ran. Tests: 3 configurations of
(arrivals, service) x 4 outputs = 12; full replay is not tested. The judge was calibrated first on two harness models:
true model 10/10, documents' model 6/10 (`judge_calibration/`).

## Files

`summary.md` (results), `results.md` / `results.csv` (tokens, cost, time, accuracy for every step), `figures/`,
`judge/`, `P09_L1_*/` (every round), `archive/` (the folders outside the repo). Code: `experiments/method_p09/`;
problem: `problems/P09_backup/`.
