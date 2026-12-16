The model is rebuilt for the current CLAUDE.md. I re-read it from disk and compared it rule by rule.

**What changed**
- **Service family:** The rule now says lognormal, "ln X ~ Normal(μ, σ²)", with μ and σ estimated by maximum likelihood using divisor n. `sim/fit.py` now computes `service_mu` (mean of ln X) and `service_sigma` (std of ln X, divisor n), and drops the exponential rate. Refit result: μ = 0.3055, σ = 0.5523, implying a mean of about 1.58 min, close to the earlier 1.577.
- **Unconditional service draws:** Requirements for customers who start service are now drawn from the lognormal, using `rng.lognormal(μ, σ)`. Previously they were exponential.
- **Customers in service at `t_start` with `total` unknown:** The requirement is drawn from the distribution conditioned on exceeding the elapsed time e. The code sets u ~ U(F(e), 1) and takes the full requirement as F⁻¹(u), with the remaining time equal to that minus e. Previously this was a fresh exponential draw. If F(e) is numerically 1, the remaining time is 0.
- **Lines compared:** Lines 92–93 (lognormal service family and divisor-n MLE) and line 80 (conditional draw via F⁻¹(u)) were the changes. Lines 39 (capacity 8), 45 (balk at N ≥ 8), 51 (Server 2 at ≥ 3 waiting), and 86–88 (arrival process) match the model with no change.

**Checks:** `tmp/debug_cond.py` confirmed that a conditional draw gives total > elapsed and departs at `t_start + (total − e)`. `tmp/debug_run.py` still runs. I did not run any fit check on the lognormal family, and I did not validate outputs.

**Parameters:** Arrival rates are unchanged, and `sim/params.json` has been regenerated.

READY FOR REVIEW

**Files read this round:** `builder/CLAUDE.md` (re-read from disk), `builder/sim/fit.py`, `builder/sim/simulator.py`.