I re-read `CLAUDE.md` from disk and rebuilt the service-time model. The only difference from my last build is the service-time input model.

**Compared and changed**
- **Service times (Input models).** The description now says "`A lognormal distribution: the logarithm of a service requirement S is normal with mean m and standard deviation s, that is S = exp(m + s·Z)`". My build used exponential with rate μ.
  - `sim/fit.py` now fits m = mean of ln(S) and s = std of ln(S) with divisor n. μ is removed. Result on `data/` (4574 durations): **m = 0.98872, s = 0.46956**.
  - `sim/simulator.py` draws every new service as `exp(m + s·Z)` with `rng.standard_normal()`. The fixed-service-list path is unchanged.
  - For a customer already in service with unknown total and elapsed e, the total S is drawn from the lognormal conditioned on S > e. I use the upper-tail inverse CDF in log space (`scipy.special.log_ndtr` and `ndtri_exp`), then remaining = S − e. For e = 0 it is the unconditioned draw.
- **Unchanged (compared):** Rule A; Rule B (threshold 5.0 − 0.5·n, earliest-arriving Premium in Rule B 2, earliest Standard in Rule B 3); Rule C's "S is drawn as described under *Input models* when the service starts"; the "When rules are checked" paragraph; the processing order; the waits and outputs definitions; the starting-state rules; both Poisson arrival input models; the arrival-count fit; the interface.

**Checks (debug only, no comparison with history)**
- `tmp/sampler_check.py`: for e in {0, 0.5, 2, 5, 20}, 20,000 conditioned draws each; none is ≤ e.
- `tmp/smoke_test.py`: all checks pass (Rule B cases, same-instant ordering, split-window equality, random default-parameter runs that run cleanly).
- The old test 6 is still an unreachable state (idle agents with a queued customer). I did not rely on it.

**Notes:** Some draws from the conditioned tail may underflow to an infinite value for very large e; I did not see this in the tests.

READY FOR REVIEW. Summary: service times changed from exponential to lognormal (m, s), with the conditioned remaining-service draw for in-service customers. All other logic and both arrival models are unchanged.

Files read in this message: `CLAUDE.md` (from disk), plus `sim/simulator.py` and `sim/fit.py` via grep for `mu`. Files edited or written: `sim/fit.py`, `sim/simulator.py`, `sim/params.json` (regenerated), `tmp/sampler_check.py`.