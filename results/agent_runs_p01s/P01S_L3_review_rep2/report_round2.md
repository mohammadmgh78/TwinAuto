# Validation report, round 2

## Problems found

None

## What I checked

- **Round-2 code against the real event log:** running `submission/round2/sim/simulator.py` with the recorded state, arrivals and service times of each of the 240 periods reproduces `data/events.csv` exactly: 0 event mismatches (times within 1e-5, same event, customer and server, same order). Balk counts match in all periods (0 mismatches), and y1 and y2 match to floating-point precision (maximum differences 1.8e-15 and 2.2e-16).
- **Round-2 code against its own log:** the same run reproduces `model_log/round2.csv` exactly (0 mismatches over 240 periods).
- **Changes from round 1 match the data:** capacity 8 (balk only when 8 are in the system), Server 2 starts when idle with at least 3 waiting, and Server 2 takes the front of the queue. These are the three rules I found in the real data in round 1 (see `reports/round1.md`), and the description and code now state them.
- **Split windows:** running the round-2 code from the state at t = 15 with the remaining service values reproduces the events of the full run from 15 to 30, and the final queue and ids, in all 240 periods.
- **Rule (b), in-service customer with unknown total:** I drew 20,000 totals for elapsed times e = 0.3, 1.0 and 2.5. All exceed e, and the empirical distribution matches the lognormal conditional on S > e (Kolmogorov–Smirnov p = 0.20, 0.62 and 0.16). Rule (c), a given total, gives the correct departure time (elapsed 1.0 and total 3.0 departs at 2.0).
- **Arrival generation (`fixed['arrivals'] = None`):** the mean number of arrivals per period matches the data with 20,000 replications: period 4 gives 32.69 (standard error 0.04) vs 32.73, and period 11 gives 34.30 (standard error 0.04) vs 34.27.
- **Fit and parameters:** `fit.py` is identical to round 1 (no difference). `params.json` is unchanged and matches the rates from the history file and the lognormal parameters μ = 0.30548 and σ = 0.55227, which I recomputed from the data.
- **Input models, re-checked on the data:**
  - Arrivals are Poisson: the dispersion of counts across days in each period is consistent with Poisson (pooled test p = 0.41), and arrivals are spread evenly over each period's thirds (p = 0.29).
  - Service is lognormal and shared by both servers: the KS p-value is 0.27, and the tail is not heavier than lognormal.
- **Aggregate stochastic check (no recorded arrivals or service):** from each recorded start state, the round-2 code gives a mean of 90 balks over the 240 day-periods (5–95% range 63–121). The real history has 114, which sits inside that range (P(≥ 114) = 0.10). The average Server 2 busy fraction per period also agrees with the data (for example, period 11: 0.66 simulated vs 0.65 real). I found no evidence of a model problem here, so I report none.

VERDICT: NO PROBLEM FOUND
