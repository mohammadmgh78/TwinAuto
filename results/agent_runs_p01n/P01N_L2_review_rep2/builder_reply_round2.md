I re-read CLAUDE.md from disk and compared it with the model. Three rules had changed, and I updated the model to match.

**What changed**

1. **Dispatch threshold for Server 2** (CLAUDE.md line 46): "the queue holds at least 3 customers when counted after step 1 (the customer at the front of the queue is included in this count)". The old model used 5. It now uses 3 (`SERVER2_MIN_QUEUE = 3` in `sim/simulator.py`).
2. **Service requirement distribution** (line 81): lognormal, with `m` = mean of ln(x) and `s` = sqrt(mean((ln x − m)²)), drawn as `exp(m + s·Z)` with `Z` from `rng`. The old model used an exponential with rate μ.
   - `sim/fit.py` now returns `service: {family: "lognormal", m, s}` instead of `mu`.
   - `sim/simulator.py` draws with `rng.standard_normal()`.
3. **Total of a customer already in service** (lines 61 and 83): if `total` is None, draw T from the lognormal conditional on T > e, using U ~ Uniform(F(e), 1) and T = F⁻¹(U). Departure is `t_start + (T − e)`. The old model drew an exponential remaining time.
   - Implemented by `_lognormal_total_given_exceeds` in `sim/simulator.py`. F and F⁻¹ use `scipy.special.ndtr` and `ndtri`, with F(0) = 0.

**Unchanged** (quoted and compared): capacity 8 and balking (lines 37–39); the Server 1 rule (line 45); the dispatch timing (line 50); event order (lines 54–55); the window and arrivals (lines 59, 63); customer ids (line 67); recording and state (line 69); outputs (lines 73–75); the arrival model with λ_p (line 79). The arrival code and its fit are unchanged.

**Checks run (debugging and input checks only, not validation)**
- `tmp/debug_sim.py`: all eight checks pass. I updated the Server 2 threshold test to 3 waiting and the remaining-service test to check the conditional draw (T > e).
- `sim/fit.py` regenerated `sim/params.json`: m = 0.3055, s = 0.5523, from 4,471 service times.
- Input check: KS of service times against the fitted lognormal gives D = 0.015, p = 0.27. This fits reasonably well, unlike the old exponential (D = 0.248).

**Choices I made**
- Used `scipy.special.ndtr` and `ndtri` for F and F⁻¹. The spec allows scipy.
- If `total` is None and e = 0, F(0) is taken as 0, so U is uniform on (0, 1).

READY FOR REVIEW

**Files read this session:** `CLAUDE.md` (from disk). `data/history.jsonl` was read by `sim/fit.py` and `tmp/check_inputs.py`. I used Grep to search `sim/*.py` for stale references. I also read the `sim/` and `tmp/` files I edited before editing them.