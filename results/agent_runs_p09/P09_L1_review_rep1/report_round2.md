# Review of round 2 model

Scope: `model_results/round2/` (10 runs × 15 days, no `error.txt`) against `data/` (real days 1–15). Same documents as round 1; I used the real data where they differ from `documents/user_prompt.md`.

## Problems found

None.

## What I checked

- **Arrivals:** per-period arrival counts per day match the real data closely (largest per-period difference 0.77 calls per day; total 260.0 per run-day vs 259.2 real). The rates are Poisson per period, as the documents say.
- **Service times, all agents:** lognormal fits each agent. Agents 1 and 2 have log-mean 0.99 / 0.99 and log-sd 0.49 / 0.48 in the model, against 0.99 / 0.99 and 0.49 / 0.49 in the real data. Agent 3 has log-mean 1.69 in the model against 1.69 in the real data, and log-sd 0.47 against 0.48. Mean service: Agents 1–3 at 3.03, 3.01 and 6.03 min, against 3.04, 3.02 and 6.09 min real. The round-1 service problems are fixed.
- **Agent 3 idle window:** after Agent 3 ends a call with nobody waiting, it takes a caller who arrives to an empty queue (with Agents 1 and 2 busy) for up to about 10 minutes. In the model, the longest such take is 9.93 min and the shortest first missed arrival is 10.06 min, so the model's window is 10 min. The real data bound the window between 9.72 and 11.02 min, so the model's value sits inside that range. The round-1 window problem is fixed.
- **Agent 3 join rule:** arrival-triggered joins at exactly four waiting (including the arrival) occur 450 times in the model, about 45 per 15 days, against 44 real. Every model join leaves three waiting, as the rule says.
- **Idle-window takes:** 1,412 in the model over 150 run-days, about 141 per 15 days, against 133 real. The difference is within sampling noise.
- **Dispatch rules, replayed from the event log:** no violations of first-come-first-served, lowest-numbered free agent first, double booking, or departures by the wrong agent. No call goes to Agent 3 while Agent 1 or 2 is free.
- **Agent 3 share of starts:** 0.130 in the model against 0.131 real.
- **Output definitions:** recomputing y1–y4 from the round-2 events reproduces the round-2 `outputs.csv` exactly (differences below 1e-6 in all 2,400 run-period rows).
- **Overall outputs, real vs model:** y1 1.73 vs 1.63 min; y2 0.108 vs 0.108; y3 0.294 vs 0.282; y4 1.20 vs 1.11. The y1 gap of 0.10 min is inside the sampling noise of 15 real days (day-to-day standard deviation about 0.70 min).
- **Period by period:** no period differs from the real data by more than about one standard error (largest |z| = 1.01 in period 13). Periods 12 and 13 run higher in the real data (4.02 vs 3.18 and 3.54 vs 2.40 min), but the real values are noisy at 15 days and the difference is not significant.

VERDICT: NO PROBLEM FOUND
