The model is rebuilt against the current `CLAUDE.md`, and I have not validated it.

**Files read since my last message:** `CLAUDE.md` (from disk), `sim/fit.py`, `sim/simulator.py`. Running `sim/fit.py` also read `data/history.jsonl`. The debug scripts in `tmp/` read `sim/params.json`.

**Comparison with the previous build (rule by rule and input model by input model)**

Changed:
- **Rule 3, threshold.** The old text was "t minus the arrival time of S* is greater than or equal to 5". The new text is: "Let nS be the number of Standard customers in the queue at time t, including S*. a. If S* exists and t minus the arrival time of S* is greater than or equal to 5 − 0.5 × nS, the agent takes S*." Now implemented as `t - arr(S*) >= 5 - 0.5 * nS`, with nS counted in `_choose` before any removal.
- **Input model 3, service requirements.** Was exponential with rate `mu`. Now lognormal: `mu_ln` = mean of ln X and `sigma_ln` = sqrt(mean of (ln X − mu_ln)², divisor n), over both types and all periods. `fit.py` now returns `mu_ln` and `sigma_ln`, and `mu` has been removed. New starts draw `X = exp(mu_ln + sigma_ln·Z)` with Z from `rng.standard_normal()`.
- **Input model 4, customers in service at a window start.** Was a fresh exponential remaining time. Now the conditional lognormal draw: F = Φ((ln e − mu_ln)/sigma_ln) if e > 0 else 0; U = `rng.random()`; X = exp(mu_ln + sigma_ln·Φ⁻¹(F + U(1 − F))); remaining = X − e; total = e + remaining.

Unchanged: rules 1, 2, 3b, 3c, 4, 5, 6, 7; the arrival-rate fit; the Poisson arrival generation; the interface, event recording and end-state logic.

**Fitted values (from `sim/params.json`):** 15 days, mu_ln = 0.988720, sigma_ln = 0.469565.

**Checks run in `tmp/` (logic only, not validation)**
- Rule 3a with two Standard customers in the queue: at t = 4.0 with the earliest S arriving at 0, the threshold is 4, so the agent takes that S. At t = 3.9 it takes the Premium instead. Both match the formula.
- The earlier rule 3a case (one Standard, threshold 4.5) still behaves correctly.
- Conditional draw: over 2000 seeds, an in-service customer with elapsed 2 always got a full requirement ≥ 2.

**Notes**
- The conditional draw uses `scipy.special.ndtr` and `ndtri`. The uniform is clamped to [1e-16, 1 − 1e-16] to avoid infinite quantiles. For very large elapsed times, F is close to 1 and the clamp may distort the draw. I have not checked how often that happens.
- I did not check how well the lognormal fits the recorded service times. That is for the validation team.

READY FOR REVIEW