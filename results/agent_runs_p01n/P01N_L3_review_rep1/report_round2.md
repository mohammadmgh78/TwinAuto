# Validation report, round 2

## Problems found

None.

## What I checked

- **Logic, full-period replay.** I ran `simulate_period` from `submission/round2/sim/simulator.py` on each of the 240 recorded periods (days 1–15, periods 0–15). Each run used the recorded starting state (including the recorded total service of customers in service), the recorded arrival times and the recorded service requirements. The simulated event sequence (time, event, customer, server) matches `data/events.csv` exactly in all 240 periods, and `y1`, `y2` and `n_balk` match the recorded values in all 240 periods. The 114 balks, 1,071 Server 2 starts and the 4,472 arrivals all agree.
- **Round-1 corrections.** Capacity is now 8 (balk when 8 or more are in the system) and Rule 2 uses a threshold of 3 (counting the front customer). Both agree with the real log, which I checked in round 1: all balks occur with 6 waiting and both servers busy, and all Server 2 starts occur with 3 or more waiting.
- **Model log.** `model_log/round2.csv` matches `data/events.csv` row for row (13,523 of 13,523 events, same times, events, customer ids and servers). Its counts (4,472 arrivals, 114 balks, 1,071 Server 2 starts) match the real log.
- **Service model (lognormal).** `fit.py` reproduces `params.json` exactly: `service_m` = 0.30548 (mean of the logs of all 4,471 service requirements) and `service_s` = 0.55227 (standard deviation with divisor n). These are the maximum-likelihood estimates for a lognormal. The lognormal fits the recorded service requirements (KS p = 0.27 in round 1 with the same parameters), while the exponential was rejected.
- **In-service draw (conditional lognormal).** For customers in service at the start of a period without a recorded total, I drew totals from the code 4,500 times (the recorded states, with total = None). Transforming each draw by `F(total)` and rescaling to `(F(e), 1)` gives uniform values (KS p = 0.95), which confirms the draw is conditioned on exceeding the elapsed service and uses the correct distribution.
- **Free runs (no recorded arrivals or service).** Each period was simulated 200 times from its recorded state with arrivals and service drawn from the fitted models.
  - Mean `y2` over the 240 periods: 0.240 simulated against 0.232 recorded. Per-period means follow the same daily pattern (for example, period 11: 0.667 simulated against 0.652 recorded).
  - Mean `y1` over periods with departures: 2.94 simulated against 2.92 recorded.
  - Total balks over the 15 days: the simulated total has mean 90 and standard deviation 18.5. The recorded total of 114 falls at the 91st percentile of that distribution (P(total ≥ 114) = 0.09). This is consistent with sampling variation, so I do not report a discrepancy. The balks are concentrated in periods 4, 5, 10, 11 and 12 in both the simulation and the recorded data.
- **Arrival model.** Unchanged from round 1 (Poisson per period, exponential interarrival times consistent with the fitted period rates). `fit.py` reproduces the arrival rates in `params.json`.
- **Not checked.** Simulation over windows that start after `t_start = 0` (the `t_start`/`t_stop` path) was not tested with recorded mid-period states. The full-period replay exercises the same event code, but a window-level check would be needed before the window interface is relied on.

VERDICT: NO PROBLEM FOUND
