The collector changed the service-time family, and I've rebuilt the model to match. Nothing else differs from the last build.

**Files read since my last message:** `builder/CLAUDE.md` (re-read from disk), `sim/fit.py`, `sim/simulator.py`, `tmp/test_sim.py`, `tmp/check_inputs.py`. `data/history.jsonl` was read by `sim/fit.py` and the input check. I did not open `data/events.csv`.

**Comparison with the current System description**
- Lines 37–94 (entities, capacity 8, balking at 8, Server 1 rule, Server 2 rule with 3 waiting, check moments, event order, initial-state handling, outputs, recording): unchanged from the last build, which already has capacity 8 and threshold 3.
- Line 102, "**Service times**: lognormal, with one pair of parameters (m, s)…": changed. My code had exponential with rate μ.
- Line 104, "m = mean of ln(s_i) and s = standard deviation of ln(s_i) (maximum likelihood: divide by the number of values…)": changed. Now implemented with divisor n.
- Line 105, fresh draws `S = exp(m + s·Z)` and the conditional remaining-service rule (U ∈ [F(e), 1), S = F⁻¹(U), R = S − e): changed. Implemented.
- Line 106, `params` must hold λ_0…λ_15, m and s: changed. `mu` is removed.

**What changed in the code**
- `sim/fit.py`: returns `lambda_0…lambda_15`, `m`, `s`. `m` and `s` come from the log of each service requirement, with `s` using divisor n. Non-positive service values raise an error.
- `sim/simulator.py`:
  - Fresh service requirements are drawn as `exp(m + s·Z)` with `rng.standard_normal()`.
  - In-service customers with no `total` use the conditional rule. It uses `scipy.special.ndtr` and `ndtri`, draws U with `rng.random()`, and clamps the result to be at least `e`, guarding against rounding.
  - Arrivals are still Poisson with λ_p, as before.
  - The stale "capacity 6" docstring is fixed.
- `sim/params.json` regenerated: m = 0.3055, s = 0.5523.

**Tests and checks**
- `tmp/test_sim.py`: all checks pass. I changed one check: the in-service customer on Server 2 can now finish before t = 2, so the test no longer assumes a fixed order. I also added checks that the remaining-service total is at least the elapsed service.
- Input check, service times: the lognormal fits the recorded service times well (KS stat 0.015, p = 0.27). The exponential it replaces fit poorly. This p-value is optimistic, since m and s were fitted on the same data.
- Input check, arrival gaps: unchanged. The gaps per period are consistent with Poisson (p between 0.08 and 0.92).

READY FOR REVIEW