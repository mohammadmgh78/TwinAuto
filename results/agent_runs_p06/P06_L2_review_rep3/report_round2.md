# Validation report, round 2

Scope: `description/round2.md`, `submission/round2/sim/` (simulator.py, fit.py, params.json), `model_log/round2.csv`, checked against `data/events.csv` and `data/history.jsonl` (days 1–15, 240 periods). Scratch work is in `tmp/`.

## Problems found

None

## What I checked

- **Event logic, all 240 periods:** I replayed each period from its recorded state with its recorded arrivals and service times, using the round 2 simulator. The event sequence (times, event types, customer ids, agents, types) matches the real log in every period, and y1 and y2 match the recorded values. `model_log/round2.csv` matches the real event log row for row (13,706 rows). This includes the round 1 Standard override rule, now written as `(t − arr(S*)) + N_S/2 ≥ 5`, which fits all 1,091 real decisions with both types waiting.
- **Window splitting:** running each period as [0, 13.7) and then [13.7, 30) from the state at 13.7 reproduces the whole-period event sequence in all 240 periods.
- **Remaining service of customers in service without a recorded requirement:** I tested `_lognormal_above` against the exact conditional lognormal CDF for elapsed times e = 0.3, 1, 2, 3, 5, 8 and 12 minutes (40,000 draws each). All draws exceed e, and the KS tests give p between 0.05 and 0.58 (the one at e = 8 is p = 0.045, which I read as chance at this sample size). The sampler is correct in distribution, and the description's memoryless rule is no longer used.
- **Service-time model:**
  - Among candidate families, the lognormal has the highest log-likelihood on the 4,574 recorded requirements (−7,554.9). Next are inverse Gaussian (−7,565.8), log-logistic (−7,584.6), gamma (−7,639.5), Weibull and exponential. The lognormal's KS test gives D = 0.007, p = 0.97.
  - `fit.py` gives m = 0.98872 and s = 0.46962, matching `params.json` (fit output reproduced exactly).
  - Service requirements do not depend on congestion at the start of service. Mean requirement by number waiting at start is 2.92–3.08 across the bins (approximate alignment of the history list with start events).
  - Predictive check with the simulator's own lognormal draws (service drawn, state and arrivals fixed, 200 replications per period, ties at mid-rank): share of periods with the recorded y outside the 5–95% range is 12% for y1 and 9% for y2 (ideal 10%). Mean PIT is 0.50 for both. The same check with service resampled from the recorded values gives 12% and 8%. The simulator's predictive spread is calibrated.
  - Total waiting over all periods (30 replications each): simulated / recorded is 0.998 for Premium and 0.994 for Standard.
- **Arrival model:** the rates in `params.json` are identical to round 1, which I checked in round 1 (counts over 15 days divided by 30 × 15; within-period timing homogeneous; dispersion consistent with Poisson). The fit code reproduces `params.json` exactly.
- **Consistency of the description with the code:** the Standard rule, the remaining-service rule, the service distribution and its parameter formulas match the implementation.

Note (not a problem): mean durations by start-time quartile in the event log show a dip in the last quartile (2.69 vs about 3.0). This comes from my own extraction of durations, which only counts customers whose departure falls in the same period as their start. It does not appear in the history service list, whose mean is 3.00 in every period.

VERDICT: NO PROBLEM FOUND
