# Validation report, round 2

Scope: `description/round2.md`, `submission/round2/sim/` (`simulator.py`, `fit.py`, `params.json`), `model_log/round2.csv`, checked against `data/` (15 days, 240 periods). Scratch scripts are in `tmp/`.

Round 2 changes from round 1: the queue holds at most 6 waiting customers (customers in service do not count); Server 2 starts at 3 or more waiting; service is lognormal, `S = exp(M + σZ)`, with one `(M, σ)` for both servers.

## Problems found

None

## What I checked

- **Queue cap (6 waiting).** `_arrive` balks when `len(queue) >= 6` (customers in service excluded). The real log agrees: all 114 balks happen with 6 waiting and both servers busy, and no join ever sees more than 5 waiting. Accepted.
- **Server 2 threshold (3 waiting).** `R2_THRESHOLD = 3` and the check is at Server 2 departure and on each join, as described. In the real log, the 1071 Server 2 starts all have 3 to 6 waiting (including the starter), and Server 2 is never idle with 3 or more waiting at a trigger. Accepted.
- **Server 1 rule and event order.** Unchanged from round 1 and still correct: the real log has no instant where Server 1 is idle with a non-empty queue. Departures are processed before arrivals at the same instant, as the description says.
- **Recorded-input replay (exact match).** I ran `simulate_period` on each of the 240 recorded periods with the recorded state, arrivals and service values (`tmp/r2_compare.py`). Results against `history.jsonl`:
  - `n_balk`: 114 simulated, 114 recorded; 0 periods differ.
  - `y2`: maximum absolute difference 0.
  - `y1`: maximum absolute difference 1.8e-15; NaN pattern identical.
  - Server 2 starts: 1071 in the replay, the same as the real log.
- **Builder's log.** `model_log/round2.csv` has 114 balks, 1071 Server 2 starts with 3 or more waiting, and no Server 1 idle-with-queue instant. These match the real log (`tmp/check_real2.py` run on the round-2 log).
- **Fit (`fit.py`) and params.** `M = 0.30548` and `σ = 0.55227` (divided by count) are the mean and population SD of `ln(s)` over all 4471 service values. They match an independent computation (lognormal MLE: `μ_log = 0.3055`, `σ = 0.5523`). `lambda` is unchanged from round 1 and matches the definition (`tmp/check_inputs.py`). Accepted.
- **Service model.** The simulator's lognormal draws match the recorded service values (two-sample KS 0.013, p = 0.52). The recorded service values show no dependence on server (Server 1 mean 1.583, Server 2 1.556) or congestion (KS low vs high waiting, p = 0.43). So an i.i.d. lognormal is consistent with the data. Accepted.
- **Remaining service with `total = None`.** The draw in `_draw_total_given_exceeds` gives `total > e` in every case, and its distribution matches the lognormal conditional on exceeding `e` (KS p = 0.15 to 0.73 for `e` = 0, 0.5, 1.5, 3, 6; `tmp/r2_draw.py`). Accepted.
- **Free-running (fitted arrivals and service, from each recorded start state).** Overall `y2` 0.239 against 0.232 recorded, and `y1` 2.924 against 2.916. Per-period `y2` and `y1` agree closely (`tmp/r2_free.csv`). Accepted.

### Residual: balks in free-running mode are lower than recorded (not counted as a problem)

- Free-running balks average 6.0 per day against 7.6 recorded (periods 4, 5 and 11 account for most of the gap).
- I did not find a cause that the evidence establishes:
  - Recorded arrivals with fitted service give 6.0 balks per day as well. So the gap is not from arrivals: the recorded arrivals and fitted service together give about 91 balks over 15 days, against 114 recorded.
  - Under the fitted model, the 15-day balk total has mean 91.4 and SD 10.2. The recorded 114 is about 2.3 SD above, which gives P ≈ 0.02 (`tmp/r2_sig.py`). The recorded service values, which reproduce 114 exactly, are a single realisation of that model.
  - Daily arrival totals are somewhat overdispersed: variance 479 against 306 under Poisson, roughly p ≈ 0.08. That is weak, and it does not explain the gap, because recorded arrivals already give about 91 balks.
- Assessment: a 2% tail event under the fitted model, with no mechanism I can point to. I am not reporting it as a problem. If the collector needs balk counts to be accurate for the decision, more days of data would settle whether the service model under-produces balks in busy periods.

VERDICT: NO PROBLEM FOUND
