I re-read `CLAUDE.md` from disk and rebuilt the model for the lognormal service requirement and the conditional in-service draw.

**Files read in this message:** `builder/CLAUDE.md`. I also edited `sim/fit.py` and `sim/simulator.py`, regenerated `sim/params.json`, and wrote or edited `tmp/test_lognormal.py` and `tmp/check_inputs.py`, which I ran. I did not read `data/` directly; the fit and the input check read `history.jsonl` in code, as before.

**Comparison with the System description**
- Logic (lines 37–62): unchanged. Selection rule 1 (line 48) still uses `w + n/2 ≥ 5`, as implemented last round. I checked the arrival, service, selection, order-of-processing, day, and outputs text against the code and found no difference.
- Input model 1 (lines 66–68), Poisson arrivals with piecewise-constant rates: unchanged.
- Input model 2 (line 70): **changed.** Was exponential with rate μ; now lognormal, `ln S ~ Normal(m, s)`.
  - Fit (line 71): m = mean of ln(service), s = standard deviation with divisor n, pooled over all periods and days, no location shift.
  - Simulation (line 72): `exp(m + s·Z)` with Z from `rng.standard_normal()`.
- Input model 3 (lines 74–77): **changed.** Was a fresh exponential remaining time; now the total S is drawn from the lognormal conditional on S > e, and the remaining time is S − e.
  - Implemented via W = 1 − U uniform on (0, 1 − F(e)], then z = −Φ⁻¹(W), S = exp(m + s·z). This is the same distribution as the specified F⁻¹(U) draw.
  - e = 0 uses the unconditional lognormal, consistent with F(0) = 0.
  - Customers with a given total still use total − e.

**Fitted values** (from recorded service times): m = 0.98872, s = 0.46956, from 4,574 service requirements. `sim/params.json` now holds `m` and `s` in place of `mu`.

**Changes made**
- `sim/fit.py`: fits m and s from the logs of all recorded service times, and rejects non-positive service values.
- `sim/simulator.py`: service draws and the conditional in-service draw follow the new model. The lognormal scale variable is named `sd`, because the agent loop uses `s` and overwrote it in my first attempt. The logic test caught that bug, and it is now fixed.

**Checks**
- Logic tests (`tmp/test_logic.py`) pass, including the threshold cases.
- `tmp/test_lognormal.py`: conditional draws are always greater than e for e = 0, 0.5, 3, 10. Their means look plausible.
- Input check (`tmp/check_inputs.py`, recorded service times only): KS of ln(service) against Normal(m, s) gives D = 0.007, p = 0.97. This is a fit check on recorded inputs, not a validation of the simulator outputs.

**Limitation:** if (ln e − m)/s exceeds about 38, the tail probability underflows and the draw raises an error instead of returning a value. That does not happen with the fitted parameters and elapsed times up to 30 minutes.

READY FOR REVIEW — rebuilt `sim/fit.py`, `sim/simulator.py` and `sim/params.json` for the lognormal service model and conditional in-service draw. Logic is unchanged.