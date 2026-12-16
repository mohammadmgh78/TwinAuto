The model is rebuilt for the new service-time model. Everything else in the System description matches the previous build.

**Files read since my last message:** `CLAUDE.md` (from disk), `sim/simulator.py` (full file). I also edited `sim/fit.py`, `tmp/test_logic.py` and `tmp/smoke_and_input_fit.py`, and ran the tests and smoke scripts.

**What changed compared with the previous build**

1. **Service requirements (Input models).** The description now says: "a lognormal distribution, with parameters `μ` … and `σ` … A requirement `X` is `exp(μ + σ·Z)` with `Z` a standard normal draw from `rng`." The exponential draw is removed. The new code is `_draw_service` in `sim/simulator.py`.
2. **Remaining service at `t_start`** (no `total` given). The description now says: "Draw `U` uniformly between `F(e)` and 1 (from `rng`), let `X = F⁻¹(U)`, and take the remaining time to be `X − e`." The new code is `_draw_remaining`. The departure is `t_start + (X − e)` and the recorded `total` is `X`. Previously I used `elapsed + draw`.
3. **Fit (`fit`).** The description now says `μ` is "the mean of the natural logarithms" and `σ` is "the standard deviation … (dividing by the number of values)". `fit()` now returns `premium_rates`, `standard_rates`, `mu` and `sigma`. The fitter raises an error if it finds a non-positive requirement, because a lognormal cannot produce one. The description doesn't say what to do in that case, so I chose to fail loudly. Tell me if you'd rather it skip such values.
4. **`sim/params.json`** was regenerated with the new keys: `mu` = 0.98872, `sigma` = 0.46956.

**Unchanged.** I compared the other sections against the previous build: the arrival rule, the agent-free rule (including the `0.5 × n_S` term and earliest-Premium choice from last round), the order of processing at the same instant, the window, recording, outputs, the end-state record, customers in progress at `t_start`, the fixed lists, and the Premium and Standard Poisson rates.

**Checks run (debugging only, not validation)**
- All 21 logic checks in `tmp/test_logic.py` pass. The test that depends on the remaining-service draw now replicates the new formula.
- The smoke runs complete and events are in time order.
- Remaining-service draws are always at least the elapsed time, for elapsed values 0, 0.5, 4 and 30.

**Fit check on recorded service times** (allowed, not a validation): a KS test against the fitted lognormal gives D = 0.007, p = 0.97. The exponential I used before fitted poorly (D = 0.29).

READY FOR REVIEW — rebuilt the service model as a lognormal in `sim/simulator.py` and `sim/fit.py`, using the new remaining-service draw and the `total` record. Regenerated `sim/params.json`. Logic and the other input models are unchanged from the last build.