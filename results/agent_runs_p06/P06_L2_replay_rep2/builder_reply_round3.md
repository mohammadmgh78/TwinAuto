The model is rebuilt for the new input models. The logic is unchanged, and the debug runs pass.

**Files read this round:** `CLAUDE.md` (re-read from disk), `sim/fit.py` (to make the edit). The fit and input-check scripts read `data/history.jsonl`. I did not open `data/events.csv`.

**What changed against the System description:**
- **Input model 2 (service requirements):** was exponential with rate by MLE. Now lognormal: `ln X ~ Normal(μ, σ)`, with μ = mean of ln X and σ = sd of ln X with divisor n. New draws are `exp(μ + σZ)` with Z from `rng.standard_normal()`. `fit()` now returns `lognormal_mu`, `lognormal_sigma` and `service_dist`, and `params.json` was regenerated. Fitted values: μ = 0.98872, σ = 0.46956, n = 4574.
- **Input model 3 (remaining service):** was the memoryless exponential draw. Now the conditional lognormal draw: F(e) is the lognormal CDF, U = F(e) + (1 − F(e))·V with V from `rng.random()`, and remaining = F⁻¹(U) − e. For e = 0 it reduces to an ordinary draw. If F(e) = 1 in floating point, remaining = 0.
- **Logic and interface:** I compared lines 37–61 (state, arrivals, service, rule 1 including `5 − 0.5 × n_S`, rules 2–3, processing order, outputs), 65 (arrivals, unchanged), 73–79 (data) and 107–124 (interface). All match the code, so nothing changed there.

**Choices the description did not cover:**
- If rounding gives U = 1.0 exactly with F(e) < 1, I clamp U to the largest float below 1, so the inverse CDF stays finite.
- The remaining time is clamped at 0 if rounding makes X − e slightly negative.

**Checks (debug and input only):**
- `tmp/debug_threshold.py`, `tmp/debug_sim.py`, `tmp/debug_state.py`: all pass, with the same results as before.
- `tmp/debug_remaining.py` (new): for e = 0, 0.5, 3, 10, 40, remaining draws are finite and non-negative. The service draw mean is 2.99 against the analytic 3.00.
- `tmp/check_inputs.py` (input check, not outputs): the service times against the fitted lognormal give KS D = 0.0072, p = 0.97, which fits well. The arrival checks are unchanged. Premium periods 0 and 2 and Standard periods 0 and 2 have the lowest p-values (0.003–0.05), as reported before. I did not change that family.

READY FOR REVIEW