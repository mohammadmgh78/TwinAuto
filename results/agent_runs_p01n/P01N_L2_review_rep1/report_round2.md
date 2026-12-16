## Problems found

None

## What I checked

- **Round-1 problems fixed.** The three round-1 problems are addressed as I asked:
  - Server 2 threshold: `S2_THRESHOLD = 3` (`submission/round2/sim/simulator.py:22`), checked in `dispatch` on the queue before the start (line 150), so the front customer is counted. This matches the data: Server 2 never starts at a queue of 0–2 and always starts at 3 or more.
  - Service: lognormal with `mu_log` and `sigma` (`fit.py`, MLE with divisor n); the sampler is `rng.lognormal(mean=mu_log, sigma=sigma)` (line 136).
  - Residual service: the conditional draw `T = F⁻¹(F(e) + U(1 − F(e)))` (`_draw_residual_total`, lines 36–45).

- **Event logic against the real log.** I replayed all 240 recorded periods through the round-2 simulator, using the recorded state, arrivals, service requirements and totals. Every period gives the same event sequence as `data/events.csv` (times, event types, customer ids, servers), and the recorded `y1`, `y2` and `n_balk` are reproduced in every period. `model_log/round2.csv` is exactly what the submitted code produces on the same inputs (240 of 240).

- **Residual draw.** I drew 20 000 residuals at each of elapsed = 0, 0.3, 1.0 and 2.5 and tested them against the conditional lognormal CDF `(F(x) − F(e))/(1 − F(e))`: KS p = 0.70, 0.32, 0.42, 0.75. All draws exceed the elapsed time. For the 225 in-service customers in the recorded period-start states, with `total` set to `None`, every drawn `T` exceeds `elapsed`, and the departure time follows `t_start + (T − elapsed)`.

- **Fit.** `fit('data')` reproduces `params.json` exactly: `lam` as counts / (15 × 30), `mu_log` = 0.30548, `sigma` = 0.55227 (divisor n). Against the fitted lognormal the 4471 recorded service requirements give KS p = 0.27, and the round-1 exponential rejection (p ≈ 1e-242) is gone.

- **Arrival model.** Unchanged from round 1 and still consistent with the data: total arrivals including balks 4586 equal arrive + balk events; per-period interarrival times are exponential (KS p 0.08–0.92); day-to-day count dispersion is consistent with Poisson (chi-square 228.4 on 224 df, p = 0.41).

- **Whole-day behaviour, free run.** I ran 15-day chains of the simulator from an empty start with random arrivals and service, 300 replications (`tmp/r2_full2.py`). Per-period means agree with the recorded data closely:
  - Server 2 busy fraction `y2` per period: e.g. period 4 sim 0.611 vs real 0.585; period 11 sim 0.663 vs real 0.652; period 13 sim 0.179 vs real 0.164.
  - Mean time in system `y1` per period: e.g. period 4 sim 3.78 vs real 3.81; period 11 sim 3.91 vs real 3.91; period 2 sim 2.73 vs real 2.62.
  - Server 2 starts per day: totals 74.1 simulated vs 71.4 recorded; by period the largest ones agree (period 4: 11.8 vs 11.0; period 11: 12.7 vs 11.8).

- **Balking (not shown to be a problem).** Conditioned on each recorded period-start state, with 200 replications per period (`tmp/r2_cond.py`), the simulator expects 90.4 balks over the 240 periods against 114 recorded, with a standard deviation of about 17.7 for the simulated total (z ≈ 1.3). The largest per-period gap is period 5 (21 recorded vs 10.0 expected, z ≈ 2.1) and period 4 is also high (37 vs 26.0); with 16 periods this is within what chance would give. The free run gives 6.2 balks per day against 7.6 recorded. This is a possible under-prediction of balking at the peak, but the evidence is not strong enough to call a problem. More days of data would settle it. I am not reporting it as a problem.

- **Model log and interface.** The simulator keeps the interface: `simulate_period` signature and return keys, `params` loaded once at import from `params.json`, no reading of `data/` at call time, and `rng` used for all randomness (`rng.random`, `rng.lognormal`, `rng.exponential`).

Scratch scripts are in `tmp/`. Nothing under `documents/`, `description/`, `data/`, `submission/` or `model_log/` was changed.

VERDICT: NO PROBLEM FOUND
