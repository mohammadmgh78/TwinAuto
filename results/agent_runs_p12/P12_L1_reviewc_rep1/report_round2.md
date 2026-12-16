# Review of round 2

## Problems found

None.

Both round-1 problems are fixed in the round-2 model:

- **Pick release (round-1 problem 1).** The round-2 code (`model/sim/simulator.py`, lines 139–145 and 207–229) holds picks until the queue has 3 orders or the head has waited 6 minutes. In `model_results/round2/events.csv` the pick starts now follow the real pattern. Run 1, day 1: order 1 arrives at 3.10 and starts at 9.10 (wait 6.0, the timer); order 2 arrives at 8.71 and starts at 13.02, the moment order 4 arrives and the queue reaches 3. Run 1, day 15: order 1 arrives at 11.24 and starts at 14.46 when the third order arrives.
- **Picker departures (round-1 problem 2).** `events.csv` now logs `depart` rows for servers 1 and 2: 15,878 of them over 10 runs, against about 15,800 pack departures.

## What I checked

- **Release rule.** The round-2 rule (queue of at least 3, or head waited at least 6 minutes) is equivalent to the real rule I wrote in round 1 (`min(a_k + 6, a_(k+2))`) in the cases that matter. Unreleased orders in the real rule are always the two newest, which is exactly what the round-2 rule holds when the queue is below 3. The round-2 timer checks the head of the queue, and a non-head order can only have waited 6 minutes after the head has, so no order is missed. I traced the cases of a queue of 3 with one picker free, a queue of 4 with both pickers busy, and a timer firing with a second order waiting; the round-2 rule gives the same starts as the real rule in each. I did not find a case where they differ.
- **Idle pickers.** No pick starts while the queue is below 3 and the head has waited less than 6 minutes. This holds in `events.csv` for the sampled days.
- **Arrivals.** Round 2 has 16,086 arrivals over 10 runs (about 1,609 per run) against 1,594 real. Period 0 (0–30 min): 76 per run against 75 real. Period 3 (90–120 min): 133.5 per run against 133 real. The arrival rates in `params.json` are unchanged from round 1.
- **Outputs.** The share of periods with a wait above 10 minutes (y3 > 0) is 434 of 2,400 rows in round 2 (18%) against 33 of 240 real (14%). Day 1, run 1 gives a mean y1 of about 6.4 minutes against 5.7 real, and a mean y2 of about 14.6 against 13.1. A single run is noisy, but both are close to the real values, and round 1 was far from them.
- **Empty outputs.** 16 of 2,400 round-2 rows have an empty y1 or y2 (no pick started or no pack ended in that period). The real data have none in 240 rows. At round-2 rates that is consistent with chance, so I do not report it.
- **Pick and pack times: not fully checked.** `params.json` and `fit.py` are unchanged from round 1. `fit.py` reads `history.jsonl`, which is not in `data/`, so the parameters cannot be recomputed. I checked 20 real picks on day 1 (picker starts to ends): mean 5.4 minutes, against the fitted lognormal mean of about 4.6. That is about 1.5 standard errors, so it is not evidence of a problem, but I could not confirm the pick-time fit. Real pack durations on day 1 (about 2.6 minutes on 6 orders) are close to the fitted exponential mean of about 2.5. The collector or builder should confirm the pick fit against the full 15-day real log.

VERDICT: NO PROBLEM FOUND
