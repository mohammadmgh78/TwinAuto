# Validation report, round 2

Scope: `description/round2.md`, `submission/round2/sim/` (`simulator.py`, `fit.py`, `params.json`), `model_log/round2.csv`, checked against `data/` (days 1–15). Scratch scripts are in `tmp/` (`tmp/r2_*.py`).

## Problems found

None.

Round 1's problem (Server 2 overflow threshold of 5) is fixed. The round-2 description and code state a threshold of 3 (`OVERFLOW_THRESHOLD = 3`). The only differences from round 1 are that threshold and the matching wording in the docstring and description.

## What I checked

- **Change from round 1.** `diff` of the round-1 and round-2 `simulator.py`: only the threshold constant and the docstring line changed. `fit.py` and `params.json` are identical to round 1.
- **Event logic against the real log, with recorded inputs.** I ran `simulate_period` from each of the 240 recorded period states, with the recorded arrival times and service values, and compared the full event list (times, event types, customer ids, servers) with `events.csv`. It matches **240 of 240** periods exactly. `y1` max error 2e-15, `y2` max error 0, `n_balk` matches in every period.
- **`model_log/round2.csv`.** It matches the real log in 240 of 240 periods. It has 1,071 Server 2 starts, the same as the real log (round 1 had 691).
- **Server 2 rule.** Every Server 2 start in the real log happens with at least 3 customers waiting (including the arriving customer at a join). The round-2 code applies the same count (after Server 1 has taken its customer, which is the same as the real count in every case seen).
- **Capacity and Server 1.** Unchanged from round 1 and still consistent with the data: no join with 8 in the system, all balks at 8, and no instant with Server 1 idle and a queue.
- **Processing order and output definitions.** Unchanged and consistent with the replay (see above).
- **State hand-off.** For 120 periods I ran 0–12 min and then 12–30 min, passing the state at t = 12 to the second run with the remaining recorded service values. The combined events match the single 0–30 run in all 120 periods, so the state at `t_stop` and the `elapsed` and `ids` handling are correct.
- **Input models.** `fit.py` gives λ_p = (arrivals in period p, including balkers) / (30 × 15), and μ = 0.30548, σ = 0.55227 (ln mean and population SD over all 4,471 service values). These match `params.json`. The lognormal matches the empirical service distribution: tail probabilities P(S > q) agree within about 0.005 for q = 0.5–4 min, and the quantiles agree closely (for example the median is 1.38 empirical vs 1.36 model). Service time does not depend on server (KS p = 0.47) or on congestion at the start (mean ln service flat across queue lengths).
- **Stochastic runs (no recorded arrivals or service).** I ran 100 replications per recorded period starting from the recorded state with Poisson arrivals and lognormal service. Overall mean Server 2 busy fraction is 0.241 in the simulation against 0.232 in the data, and the per-period pattern follows the data (for example periods 4, 5 and 11 are the busiest in both).

## Observation (not reported as a problem)

Balks are somewhat higher in the real data than in stochastic simulation, though the gap is not large enough to establish a rule error:

- With the recorded arrivals and states and lognormal service, the simulation gives about 91 balks over the 240 periods (sd about 10). The data have 114. The probability of 114 or more is about 0.02.
- The excess is concentrated in periods 4 and 5 (data 58, simulation 37 ± 7, probability about 0.003), which are the busiest periods.
- Two checks show the lognormal service model is not the cause on its own: resampling recorded service values i.i.d. gives about 89 balks, and shuffling them within each period gives about 100 (sd 7). The recorded order gives 114, so the sequence of service times within a period matters somewhat. I could not find a rule that accounts for this: service times do not depend on congestion or on server, and the per-period mean is not elevated in the busy periods (periods 4 and 5 have the mean ln service of the other periods).

This is a small residual, mostly from one part of the day, and it could be chance at p ≈ 0.02. I am not claiming it as a problem. To settle it, the collector should check the balk count per period by day, and the next round's validation should include the balk distribution from stochastic runs against the recorded data.

VERDICT: NO PROBLEM FOUND
