# Validation report, round 2

## Problems found

None.

Both round-1 problems are fixed in round 2:
- Server 2 starts at 3 waiting customers (`S2_MIN_WAITING = 3`, matching the real log, see round 1 report).
- Service is lognormal with the fitted (m, s) = (0.305482, 0.552269), matching the real service requirements (see round 1 report). The simulator draws S = exp(m + s·Z), and fit.py uses the ML estimates with divisor n as the description says.

## What I checked

- **Replay with recorded inputs (`tmp/replay.py`).** With the recorded state, arrivals and service requirements of each period, the round-2 simulator gives the same event sequence as `data/events.csv` in all 240 periods: same event types, customers, servers, times (to 1e-5), and tie order. y1 and y2 agree with the history to about 2e-15, and n_balk exactly.
- **Model log.** `model_log/round2.csv` (13523 rows, equal to the real log's counts by event type) is exactly what the round-2 code produces under the replay above.
- **Window splitting (`tmp/split.py`).** Running [0, 15) and then [15, 30) from the returned state, with the remaining service list, gives the same events as one whole-period run in all 240 periods.
- **Server 2 rule.** Covered by the exact replay. The real log has no Server 2 start with 2 or fewer waiting, and every Server 2 start with 3 or more waiting, at the two check moments.
- **Capacity of 8.** Balks occur only at 8 in the system, and no arrival is admitted at 8 (covered by the replay).
- **Parameters and fit.** The params.json values equal the fit recomputed here from `history.jsonl`: m = 0.305482, s = 0.552269 (divisor n), and the arrival rates equal counts / (15 × 30). The fit uses only history.jsonl.
- **Service distribution.** The lognormal fit is not rejected (KS on all 4471 requirements: D = 0.015, p = 0.27; KS on the 4002 starts for customers arriving in the period: p = 0.16). Service does not depend on the server (means 1.56 and 1.53), on the period (period means 1.48 to 1.67, no trend), or on the load at start (mean 1.54 to 1.58 across waiting-count bins), and service requirements show no lag-1 correlation (r = 0.005, p = 0.74).
- **Remaining service of customers in progress.** The conditional draw for a customer with no given total, u ~ Uniform(F(e), 1) and requirement F⁻¹(u), gives samples that are all ≥ e and match the lognormal conditioned on exceeding e (KS p = 0.11 at e = 0.5). With e = 0 it matches the unconditional lognormal (KS p = 0.74).
- **Free run against the real system (`tmp/free_dist.py`, `tmp/balk_fixedarr.py`).** Simulating from the recorded states, 500 replications over the 15 days give a mean of 90 balks against 114 real (sd 17; P(total ≥ 114) = 0.09). The mean Server 2 busy fraction is 0.240 against 0.232 real, and the mean y1 is 2.93 against 2.92 real.
- **Watch items, not counted as problems.**
  - With the recorded arrivals fixed, the lognormal service gives 91 balks in total (sd 11) against 114 real. An empirical bootstrap of the real service requirements gives 89, so the gap is not a shape effect of the lognormal. The real service sequence has no detectable dependence on load or serial correlation. The gap is about 2 standard deviations, and the free run (which also includes arrival randomness) is within about 1.3 standard deviations. Peak periods 4 and 5 show more real balks than the model, and periods 3 and 12 fewer. I cannot attribute this to a rule error, because the exact replay matches the real log.
  - The arrival process is unchanged from round 1. Counts per period, within-period halves (first vs second 15 minutes, chi-square 9.4 on 16 df), and Poisson-like dispersion are consistent with the piecewise-constant Poisson model. The time-rescaled interarrival KS gives p = 0.009 (mean of the transformed values 0.487), which is marginal, and I have not treated it as a problem.

VERDICT: NO PROBLEM FOUND
