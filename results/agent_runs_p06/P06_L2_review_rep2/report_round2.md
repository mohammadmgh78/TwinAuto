# Validation report, round 2

Scope: `description/round2.md`, `submission/round2/sim/` (`simulator.py`, `fit.py`, `params.json`), `model_log/round2.csv`, checked against `data/` (days 1–15). Scratch scripts are in `tmp/`. Nothing outside `tmp/` and `reports/` was changed.

## Problems found

None

## What I checked

- **Queue rule (round-1 problem 1 fixed).** The rule in the description and the code is: the longest-waiting Standard customer is taken if `w + 0.5 × n_S ≥ 5`, where `n_S` counts all waiting Standard customers including it; otherwise Premium (rule 2), otherwise Standard (rule 3). I replayed the submitted simulator on all 240 recorded periods, with the recorded arrivals, service times and start states (`tmp/events_match2.py`, `tmp/replay_builder.py`). Its event sequence matches `data/events.csv` on all 13,706 rows, and its `y1` and `y2` match the recorded values in all 240 periods (0 differences). The rule is applied only at departures, departures are processed before arrivals at the same instant, and agents are chosen lowest-numbered first, as the description says.
- **Builder's log.** `model_log/round2.csv` is exactly what the submitted code produces on the same replay (0 row differences).
- **Lognormal service model (Input model 2).** `fit.py` gives `m = 0.9887`, `s = 0.4696` (divisor n), which are the values in `params.json` (exact match). On the 4,574 recorded requirements the lognormal fit is not rejected (KS p = 0.97). Gamma and Weibull are rejected (p = 0). Quantiles agree from the 5th to the 95th percentile (for example, deciles: data 1.26, 1.67, 1.97, … 5.82; model 1.24, 1.65, 1.96, … 5.82). The skewness and kurtosis of the log-requirements are near 0 (−0.01 and 0.14). The mean of the requirements is 3.00 min, and their CV is 0.50, as in the data.
- **Residual service at period start (Input model 3).** For the 436 customers in service at a period start, I computed `u = (F(total) − F(e)) / (1 − F(e))` with the recorded totals and elapsed times, using the fitted lognormal `F`. Under the conditional rule these values should be uniform on (0, 1): mean 0.50, KS p = 0.32, deciles 0.10, 0.26, 0.51, 0.72, 0.90. The recorded residual mean is 1.83 min, and the rule's draws give 1.83 min on the same customers. The exponential assumption from round 1 is not used.
- **Arrivals (Input model 1).** Unchanged from round 1, and still correct: `lam_p` and `lam_s` match the MLE formula, and `fit.py` reproduces `params.json` exactly. Within-period homogeneity holds (first versus second half of each period, chi-square p = 0.56 for Premium, 0.28 for Standard).
- **Free simulation (all inputs simulated, days chained from empty).** I ran 600 simulated days (40 replications of the 15 recorded days) and compared per-period outputs with the recorded values. Overall means agree: `y1` 1.26 real vs 1.35 simulated, `y2` 1.08 vs 1.10. The per-period z-scores of (real mean − simulated mean) over the 15 real days are within noise: sum of squared z is 15.4 for `y1` and 16.9 for `y2` over 16 periods. The largest single z is −2.3 (`y2`, period 15), which is what chance gives over 32 tests. Day-level dispersion of `y1` is 1.00 real vs 1.15 simulated; with 15 real days the standard error of that sample sd is about 0.18, so this is not a clear difference.
- **Interface smoke test.** Partial-window calls (`t_start = 0` to `12`, then `12` to `30` with the returned state) run without error and return consistent states and ids. This was only a smoke test, not a comparison with the log.

Limits of this review: the queue rule's exact form (coefficient 0.5 on `n_S`, threshold 5) was fitted to the 15 recorded days, and the replay confirms it reproduces them, but the data cannot prove it is the mechanism the call centre uses. The free-simulation comparison has low power at 15 real days, so it rules out large errors only.

VERDICT: NO PROBLEM FOUND
