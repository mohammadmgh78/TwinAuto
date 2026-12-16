The model now uses the lognormal service model. The tests pass, and the new lognormal fit looks good on the recorded inputs.

**Files read since my last message:** `CLAUDE.md` (from disk, before comparing). The fit and input-check scripts also read `data/history.jsonl`. I did not open `data/events.csv`.

**Comparison against the current `CLAUDE.md`**
- Line 69 (service) changed. It was exponential with rate μ. It is now lognormal, with `m` = mean of log W and `s` = root of the mean squared deviation (divisor n).
- Line 71 (remaining service) changed. It was Exp(μ). It is now the lognormal conditioned on W > elapsed, drawn by inverse transform.
- Lines 47–50 (queue rules), 42–43 (arrivals), 54 (event order), 58–61 (outputs), 65–67 (arrival models) and 88–126 (interface) are unchanged from the last version.

**What changed in the code**
- `sim/fit.py`: returns `lognormal_m` and `lognormal_s` in place of `mu`. The arrival rates are unchanged.
- `sim/params.json`: refitted to m = 0.9887, s = 0.4696 (4574 service times, 15 days).
- `sim/simulator.py`:
  - A new service requirement is `exp(rng.normal(m, s))`.
  - For a customer in service at `t_start` with unknown total, U is drawn with `rng.random()`, then u = F(e) + (1 − F(e))·U and W = exp(m + s·Φ⁻¹(u)), using `scipy.special.ndtr` and `ndtri`. The departure is at `t_start + (W − e)`, and the end-state `total` is W.
  - `mu` and the exponential remaining-service draw are gone. The Poisson interarrival draws still use the exponential, which is correct for arrivals.

**Tests (my debug tests in `tmp/`)**
- The earlier scenarios and the split-run consistency check still pass.
- New check: for 200 seeds, the drawn total exceeds the elapsed time, and the departure event occurs at `t_start + (W − e)`.
- Input check (recorded service times only): the lognormal KS statistic is D = 0.007, p = 0.97, so the family fits well. Arrivals are unchanged, with dispersion near 1.

**Choices I made**
- `rng.random()` returns [0, 1), where the description says (0, 1). The endpoint 0 has probability zero.
- The model uses `scipy.special` (`ndtr`, `ndtri`) for the normal CDF and inverse. This is within the permitted libraries.

READY FOR REVIEW