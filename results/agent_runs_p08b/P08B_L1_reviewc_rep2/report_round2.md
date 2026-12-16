# Round 2 review

## Problems found

### 1. Arrival rates are constant over the day in the model, but the real arrivals vary strongly by period

**What the model does.** Each class arrives as a Poisson process with one rate for the whole day: `lambda_P = 0.2747` and `lambda_S = 0.4376` per minute (`model/sim/params.json`). The arrival generator (`model/sim/simulator.py:87-100`) uses that same rate in every period. Under this model the expected number of calls is the same in every 30-minute period, about 320 per period over 15 days (about 21 per period per day).

**What the real system does.** Calls per 30-minute period, summed over the 15 real days (`data/events.csv`, all calls = `arrive` + `balk` rows, total 5,129 = 1,978 Premium + 3,151 Standard):

| Period (min) | 0 (0–30) | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 (450–480) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Calls (15 days) | 187 | 220 | 327 | 413 | 453 | 418 | 280 | 193 | 237 | 376 | 426 | 458 | 395 | 323 | 235 | 188 |
| Balks | 0 | 0 | 4 | 22 | 72 | 17 | 7 | 0 | 0 | 10 | 49 | 55 | 29 | 5 | 0 | 0 |

The counts range from 187 to 458 per period against a constant-rate average of about 320. The first and last periods are low and the midday and afternoon periods are high. Hourly counts show the same pattern: 407 calls in 0–60 min and 782 in 120–180 min, while a constant rate would give about 640 per hour block.

**Evidence the model is off.** The real balks follow the high-arrival stretches. There were 270 real balks (4 Premium, 266 Standard), 89 of them in 120–180 min and 104 in 300–360 min, and none in the first or last hour. Per day the real system balks 7 to 30 calls (mean 18). The round-2 model balks 825 calls over 150 day-runs (5.5 per day):
- Standard balk share: model 820 of 31,451 Standard calls (2.6%); real 266 of 3,151 (8.4%).
- Premium balk share: model 5 of 19,921 (0.03%); real 4 of 1,978 (0.2%).
- Calls still waiting at the end of the day: the model leaves 82 joined callers unserved over 150 day-runs (about 0.55 per day). The real log leaves one over 15 days. The real afternoon arrivals are low (periods 14–15: 235 and 188 calls) and the model's late-day rate is the high average, which is consistent with a constant-rate model building backlog at the end of the day.
These gaps are consistent with the same cause: the constant-rate model does not put the peaks where the real system has them, and the queue dynamics are convex, so a constant mean rate understates congestion at the peaks.

**What the rule should be.** Replace the single rate per class with one Poisson rate per class for each 30-minute period. Estimate each rate from the real data as

`lambda_(c,k) = (number of calls of class c in period k over the 15 days) / (15 × 30)` minutes,

where "calls" means `arrive` plus `balk` rows, grouped by the period `k` containing the call time. Generate arrivals period by period, with rate `lambda_(c,k)` in period `k`. The documents' statement that "each type's call rate is the same all day" (`documents/user_prompt.md`, point 1) is contradicted by this evidence. I counted only the total over both classes per period, so the split by class within each period is not checked here. The collector should compute the per-class counts from `data/events.csv` before fitting.

## What I checked

- **Round-1 bug is fixed.** A finished call now frees its agent (`model/sim/simulator.py:169`, `busy[dep_k] = None`). Round-2 events show 50,465 `start` events across 150 day-runs (about 336 per day), against 324 per day in the real log. Each call departs once (for example caller 1 departs only at 4.17), and there are no boundary `depart` artifacts at 30, 60, … 450 min.
- **Output format.** Round-2 `outputs.csv` has 2,400 rows (10 runs × 15 days × 16 periods) with no empty or NaN values.
- **Arrival rates overall.** The fitted rates match the real counts over the whole day: `lambda_P = 1978/(15·480)` and `lambda_S = 3151/(15·480)`. The model's arrivals (19,921 Premium and 31,451 Standard calls over 150 day-runs, about 133 and 210 per day) match these overall rates. The problem is the time profile, not the total.
- **Service times.** A sample of model call durations (about 3.2 min mean over the first 16 calls of run 1 day 1) and of real durations (about 3.0 min over 12 calls, day 1) agree with the fitted mean `exp(mu + sigma²/2) ≈ 3.12` min. I did not test the lognormal shape in detail.
- **Balk rule.** Premium balks at 8 or more waiting, Standard at 5 or more, and the count is of waiting callers only. The real log agrees: for example, the Standard call that balked at 119.68 (day 1) had five Standard callers waiting, and the Standard callers who joined at 118.54 and 119.61 had three and four waiting. The code (`simulator.py:14`, `:179`) matches.
- **Priority rule.** Rule 1 (Standard waited at least 5 min), rule 2 (longest-waiting Premium), rule 3 (longest-waiting Standard), and the agent order 1, 2, 3 (`simulator.py:130-149`) match `documents/user_prompt.md`.
- **Parameters.** `params.json` is unchanged from round 1. `fit.py` still reads `data/history.jsonl`, which does not exist in `data/`, so the service parameters cannot be reproduced from the folder as laid out. This is a reproducibility gap, not a difference in the round-2 output.
- **Not run.** I could not run the model. Problem 1 rests on the real per-period counts and on the mismatch of balk shares and end-of-day backlog between the logs. I did not run a constant-rate versus time-varying-rate comparison.

VERDICT: PROBLEMS FOUND
