# Review of round 2

## Problems found

None.

## What I checked

- **Description change:** `description/round2.md` makes the one change my round-1 report asked for. Rule 1 now reads `w(S*) ≥ 5 − 0.5·n_S`, with `n_S` the number of Standard customers in the queue at `t`, counting S*. The rest of the description is unchanged from round 1 apart from wording about the threshold check.
- **Code change:** `submission/round2/sim/simulator.py` differs from round 1 only in `_pick`. It counts the Standard customers in the queue (`n_s`) and tests `t − arr(S*) ≥ WAIT_LIMIT − 0.5·n_s`. The Premium-first and Standard-fallback branches are unchanged. `fit.py` and `params.json` are byte-identical to round 1, so the input models are unchanged.
- **Replay of recorded periods:** using the recorded state, arrivals and service times, the round-2 simulator reproduces the recorded `y1` and `y2` in all 240 periods (0 mismatches). It also reproduces the full event sequence of `data/events.csv` in all 240 periods (agent numbers, customer ids, and the order of simultaneous events).
- **Dispatch decisions in the real log:** I extracted all 2236 dispatch decisions (an agent freed while the queue was non-empty). Among the 1091 decisions where both a Standard and a Premium customer were waiting, the round-2 rule gives 0 errors. Round 1's rule gave 257 errors across all decisions.
- **Model log:** `model_log/round2.csv` has 13707 rows, the same as `events.csv`. It matches the current round-2 simulator output in all 240 periods, and it matches the recorded events in all 240 periods.
- **Input models (unchanged, rechecked):**
  - Arrivals: Poisson per type and period. Variance-to-mean of the per-period counts is about 1 for both types. Arrival times are uniform within the period (KS p ≈ 0.68 and 0.69). The fitted rates equal counts ÷ (30 × 15).
  - Service: lognormal with `mu = 0.98872`, `sigma = 0.46956`. The ln-values are close to normal (KS p = 0.97). No difference by type, agent or period beyond sampling error.
  - Remaining service of customers in progress at period start: the conditional PIT of the recorded totals is uniform (KS p = 0.32, n = 436), consistent with the conditional-inversion description.
- **Limits of what the data can show:**
  - The threshold formula is supported tightly for `n_S` = 1 to 5 (feasible intervals (4.45, 4.64], (3.99, 4.01], (3.49, 3.52], (2.99, 3.01], (2.46, 2.56], each containing the formula value).
  - For `n_S` ≥ 6 there are 25 decisions with both types waiting. All chose Standard, with waits from 3.02 to 8.48 minutes, and the formula thresholds there are 2.0 or lower. These are consistent with the formula but do not test its exact value. The data show one decision at `n_S` = 10 (chose S, waited 5.38), so the claim in the description that the threshold is 0 or negative at `n_S` ≥ 10 is consistent with the data but barely tested.
  - Partial windows (`t_start` > 0 or `t_stop` < 30) and `fixed` inputs set to `None` were not run against recorded data. The code paths were read only.

VERDICT: NO PROBLEM FOUND
