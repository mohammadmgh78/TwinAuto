Rebuilt for the updated System description. The service family and the conditioned in-service draw changed. I made both edits, refit the parameters, and re-ran the debug checks.

**What changed (compared line by line with the disk copy)**
- **Service distribution (lines 96–98).** Was exponential with rate μ. Now lognormal, `T = exp(M + S·Z)`, with M the mean of ln T and S the population SD (divisor n) of ln T.
  - `fit.py` now computes `service_M` and `service_S`, and `service_rate` is gone.
  - `simulator.py` draws new service as `exp(M + S·Z)` with `rng.standard_normal()`.
- **In-service customer with `total = None` (line 71).** Now the full requirement is drawn from the lognormal conditioned on exceeding `elapsed`. `U` is uniform on `(F(elapsed), 1)` and the full requirement is `F⁻¹(U)`. The code uses `scipy.special.ndtr` and `ndtri`. The completion time is `t_start + (total − elapsed)`, and `total` is set to the drawn full requirement.
- **Unchanged from the previous round.** Lines 40–41 and 55–56 (capacity 8), line 61 (Server 2 threshold 3), the processing order (line 47), the start rules (lines 48, 60, 62–64), the recording rules (lines 76–82), the outputs (lines 86–88) and the arrival model (lines 92–94). I compared each of these line by line against the disk copy.

**Parameters and checks**
- `sim/params.json`: `service_M` = 0.30548, `service_S` = 0.55227. The arrival rates are unchanged.
- Debug on made-up inputs (`tmp/debug_trace.py`): the fixed-service trace still matches the threshold-3 rule, and the mid-window case runs with the conditioned draw.
- Conditional draw (`tmp/cond_check.py`): for elapsed = 0, 0.5, 2, 10 and 40, all 20,000 draws per value exceed `elapsed`.
- Input check (`tmp/input_check2.py`, recorded service times only): KS statistic 0.015, p = 0.27 against the fitted lognormal. The fit is reasonable.

**Files read this round**
- `builder/CLAUDE.md` (re-read from disk)
- `builder/sim/fit.py` and `builder/sim/simulator.py` (read before editing)
- `data/history.jsonl`, through `fit.py` and `tmp/input_check2.py` only. I did not read `data/events.csv`.

READY FOR REVIEW