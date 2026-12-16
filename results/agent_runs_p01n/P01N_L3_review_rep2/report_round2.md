# Validation report, round 2

Scope: `description/round2.md`, `submission/round2/sim/` (`simulator.py`, `fit.py`, `params.json`), `model_log/round2.csv`, checked against `data/events.csv` and `data/history.jsonl` (days 1–15). Scratch scripts are in `tmp/` (`r2_fixed.py` for the replay, `r2_final.py` for the free-run comparison).

## Problems found

None

## What I checked

- **Replay of the real periods (logic):** I ran the round-2 `simulate_period` on all 240 real periods, starting from the recorded state with the recorded arrivals and service requirements, and with the carried-over in-service totals taken from the real departure times. All 240 periods reproduce the real event log exactly (same events, same customer ids, same times within 1e-4). Its `y1` and `y2` match the `history.jsonl` values (largest differences 3e-7 and 2e-8), and `n_balk` matches in every period. This confirms capacity 8, the Server 2 threshold of 3 (front customer included), the order of processing, FCFS, and the state handling at `t_start`.
- **Round-2 model log:** it has the same event counts as the real log (4,472 arrive, 4,471 start, 4,466 depart, 114 balk, 1,071 Server 2 starts). The round-1 faults (486 balks, 464 Server 2 starts) are gone.
- **Server 1 and Server 2 rules in the code:** the rule `len(queue) >= S2_THRESHOLD` with `S2_THRESHOLD = 3` applies at service completion and at each arrival, after the Server 1 rule, as the description says. Server 1 is never idle with a non-empty queue after an instant in the real data (checked in round 1, same ordering rules).
- **Service input model:** the lognormal fit in `fit.py` is the MLE: m = mean of ln x = 0.30548, s = sd of ln x = 0.55227, which match `params.json`. Mean service is exp(m + s²/2) = 1.581, against 1.577 observed. Real service quantiles against the lognormal: 90%: 2.74 vs 2.76; 95%: 3.31 vs 3.37; 99%: 4.55 vs 4.91. The lognormal's upper tail is slightly heavier than the data's, and the fit is close throughout. Service times do not depend on the queue length at the start of service (means 1.55 to 1.62 for queue lengths 1 to 6), and the means by server are similar.
- **Conditional draw for customers in service at `t_start`:** I checked `_conditional_lognormal` directly. For elapsed times e = 0.1, 0.5, 1, 2, 4, the transform F(X) is uniform on (F(e), 1) (Kolmogorov–Smirnov distance 0.004 to 0.010 from uniform, for 20,000 draws each), and X is always ≥ e. This matches the rule in the description.
- **Arrival input model:** the per-period rates are the MLE (arrivals including balkers divided by 15 × 30 minutes), as the description says. In a free run of 300 replications, simulated arrivals per period match the real per-period counts (for example, period 4: 32.7 per day simulated against 32.7 real; period 11: 34.2 against 34.3). Within each period, arrival times are spread evenly across 5-minute bins (no sign of a within-period rate change).
- **Free run against the real system** (fitted inputs, 400 replications of 15 days each, chained across the 16 periods from an empty start):
  - Server 2 utilisation: real 0.2315; simulated mean 0.2449 with standard deviation 0.0095 across days (z = −1.4).
  - Server 2 starts per day: real 71.4; simulated 74.3.
  - Mean time in system of departing customers: real 3.20; simulated 3.26 (300 replications).
  - Balks per day: real 7.6; simulated mean 6.1 with standard deviation 1.2 across days (z = 1.2).
- **Balks, noted but not a problem:** the real 15-day total of 114 balks is above the free-run mean of about 92. With the real arrivals fixed and only service random, the 15-day mean is 93 (standard deviation 12), so the real total is about 1.8 standard deviations high (P ≈ 0.04). With all inputs random, P(total ≥ 114) ≈ 0.10. With the real service sequence fixed and arrivals random, the mean is 86. The arrival-time pattern and the service-by-queue pattern show no misfit that would explain this. The evidence is not strong enough to call it a model error, but the collector should look at it again if more data arrive. Settling it needs more days of data, not a model change.
- **`fit.py`:** correct for the stated rules. It uses all services and all arrivals (including balkers), with the expected per-period count divided by minutes observed.
- **Minor, code only:** the comment in `apply_server_rules` in `simulator.py` still says "at least 5 are waiting" while the code uses `S2_THRESHOLD = 3`. The behaviour is correct, but the comment should be updated so it matches the description.

VERDICT: NO PROBLEM FOUND
