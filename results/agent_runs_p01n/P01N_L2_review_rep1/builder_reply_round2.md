The model has been rebuilt to the new System description. The changes are below, and the debug and input checks pass.

Files read this round: `CLAUDE.md` (from disk), `sim/simulator.py`, `sim/fit.py` (before editing). Scripts also read `data/history.jsonl` (fit and input check) and `sim/params.json` (input check). I did not open `data/events.csv`.

**What changed against the previous build**
- **Server 2 threshold (Server Rules; Dispatch step 2):** was 5, now 3. The text says "at least 3 customers ... counting the front customer itself". `S2_THRESHOLD = 3` in `sim/simulator.py`, and the comments were updated.
- **Service requirements (Input models):** were exponential with rate `mu`. Now lognormal: `rng.lognormal(mean=mu_log, sigma=sigma)`.
- **Residual service (Input models):** was an exponential draw. Now `T = F⁻¹(F(elapsed) + U(1 − F(elapsed)))`, with `U` from `rng` (drawn from (0, 1)). The departure is at `t_start + (T − elapsed)`, and the state `total` is `T`.
- **`fit()` return:** was `lam` and `mu`, now `lam`, `mu_log` and `sigma`. `sigma` uses divisor `n`, as specified.
- **Unchanged:** the arrivals section, capacity 8, balking, event ordering, the dispatch order, start and depart rules, the window and output definitions, the `record` format, and both interface signatures.

**Refit:** `sim/params.json` now holds `lam` (16 values, unchanged), `mu_log` = 0.30548 and `sigma` = 0.55227.

**Checks** (debug only; I did not validate the outputs)
- `tmp/debug_sim.py`: all cases pass, including the rule replay with the threshold of 3.
- Residual draws (5000 per elapsed value at 0, 0.5, 2 and 5): every `T` exceeded `elapsed`.
- Input check against recorded inputs:
  - Service times vs lognormal: KS 0.0149, p = 0.27, so the family fits.
  - Arrival gaps vs exponential per period: no period below p = 0.05.

**Note:** the service fit is now much better than under the exponential, which the earlier input check rejected.

READY FOR REVIEW