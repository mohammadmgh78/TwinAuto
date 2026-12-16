The System description changed in two places, and the model now matches it.

**Rule-by-rule comparison with the current CLAUDE.md:**
- Entities, capacity, queue (lines 37–43): unchanged.
- Arrivals and balking (lines 47–50): unchanged.
- Rule S1 (line 54): unchanged.
- Rule S2 (lines 55, 70): unchanged from last round. Threshold 3.
- Start-rule order, processing order, `start`/`depart` recording (lines 56–64): unchanged.
- Given state, total given (line 71): unchanged.
- **Given state, total None (line 72): changed.** The remaining service is now drawn from the lognormal conditioned on exceeding the elapsed time. Previously it was an unconditional exponential draw.
- Window, fixed inputs, outputs (lines 76–86): unchanged.
- Arrivals input model (line 90): unchanged.
- **Service input model (line 92): changed.** Lognormal exp(M + S·Z), with M and S fitted by MLE. Previously exponential with rate μ.
- Interface (lines 112–148): unchanged.

**What changed in the code:**
- `sim/fit.py`: fits M = mean of log(service) and S = population standard deviation of log(service), the MLE. It returns `M` and `S` in place of `mu`. The fitted values are M = 0.3055 and S = 0.5523, from 4471 service values. λ_p is unchanged.
- `sim/simulator.py`:
  - New-start service draws use `rng.lognormal(M, S)`.
  - For an in-service customer with total None, F(e) is the lognormal CDF at e, u is drawn from U(F(e), 1), total = exp(M + S·Φ⁻¹(u)), and the completion time is t_start + (total − e). The total is stored, so `state` reports it.
- `params.json` was regenerated with M and S.
- `tmp/debug_sim.py`: parameters updated to M and S. The rule replay and split-window checks still pass. A separate check drew 2000 in-service customers with random elapsed times, and every drawn total exceeded its elapsed time.

I did not check the lognormal fit against the recorded service times. The debug checks use made-up inputs only.

READY FOR REVIEW — Service is now lognormal (M, S fitted by MLE). Remaining service for in-service customers with total None is drawn conditionally on exceeding the elapsed time. Everything else already matched the description.

Files read in this message: `CLAUDE.md` (re-read from disk). Files edited or run: `sim/fit.py`, `sim/simulator.py`, `sim/params.json` (regenerated), `tmp/debug_sim.py`. No `data/` files were read directly; `fit.py` read `data/history.jsonl` to estimate the parameters.