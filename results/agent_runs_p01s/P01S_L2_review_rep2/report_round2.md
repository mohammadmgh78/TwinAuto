# Validation report, round 2

## Problems found

None.

The round-1 Server 2 problems are fixed. Round 2 uses the threshold of 3 waiting customers and the front-of-queue pick for Server 2, which is what the recorded data show (see `reports/round1.md`).

## What I checked

- **Event logic against the real log.** I ran the round-2 simulator (`submission/round2/sim/simulator.py`) period by period from the recorded starting state, with the recorded arrivals and service times, the same way the model log was produced.
  - All 240 periods reproduce the real event log: the same 13,523 events, in the same order, with times within 1e-5.
  - Outputs match the recorded ones: max difference in y1 about 3e-7, in y2 about 2e-8, and total balks 114 = 114.
  - `model_log/round2.csv` agrees with this: 4471 starts (1071 at Server 2, same as the real log), 114 balks, 4472 arrivals.
- **Server rules as written in the description.**
  - Server 1 takes the front of the queue whenever it is idle (all 3400 real Server 1 starts are from the front). Correct.
  - Server 2 tests only when it becomes free and when a customer joins, at 3 or more waiting, including the joiner and after Server 1's take at that instant, and takes the front. Correct against all 1071 real Server 2 starts.
  - Capacity of 8 (queue plus both servers), balking and the n_balk count. Correct.
  - Same-instant ordering (departures before arrivals, Server 1 before Server 2, Server 1 rule before the Server 2 test). Correct.
  - Non-preemptive service, service start and end times. Correct.
- **Customers in service at t_start.** Checked with the recorded totals in the replay above. The conditional draw for a customer with no given total (`_draw_conditional`) is unchanged from round 1. Its empirical CDF matches the theoretical conditional CDF at e = 0, 0.5 and 1.5, and every draw exceeds e. Correct.
- **Input models (unchanged from round 1).**
  - `fit.py` and `params.json` are byte-identical in content to round 1 (`fit.py` identical, params identical). I checked the input models in round 1: Poisson arrivals with a rate per period (rates equal arrivals per period over 15 × 30 minutes; dispersion and exponential-interarrival checks pass), and lognormal service with one distribution for both servers (mu = 0.3055, sigma = 0.5523; KS p = 0.27; no server difference, two-sample KS p = 0.43). Those checks still hold for this round.
- **Free-running behaviour (fresh random arrivals and service, 400 simulated 16-period days, state carried between periods as in the description).**
  - Mean time in system (period average): 2.98 simulated, 2.92 recorded. Close.
  - Mean Server 2 busy fraction (period average): 0.250 simulated, 0.232 recorded. Close.
  - Balks per 15-day block: the simulated mean is 88.7 (sd of a 15-day total by bootstrap over simulated days is about 4.7 × √15 ≈ 18). The recorded total is 114, which is about the 92nd percentile of the simulated distribution. This gap is not large enough to call a problem: with 15 days of data, a one-off of this size is plausible. I am noting it so the collector can check it if round 3 changes the arrival or service models.
- **Description and interface.** The description matches the round-2 code on every rule and input model listed above. The `simulate_period` interface and `record=True` output work as `interface.md` requires.

VERDICT: NO PROBLEM FOUND
