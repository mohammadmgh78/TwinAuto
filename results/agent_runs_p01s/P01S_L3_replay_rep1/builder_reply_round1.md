The model is built in `sim/`, and the hand-checked test scenario and the other debug tests pass.

**Files read since my last message (none yet, this is the first message):** `builder/CLAUDE.md` (re-read from disk at the start of this build), and a directory listing of the builder folder. I also read `data/history.jsonl` through `sim/fit.py`, using only its `arrivals` and `service` fields. I did not open `data/events.csv`.

**CLAUDE.md check:** `sim/` did not exist, so there was no prior model to compare against. I built everything from the System description as it stands on disk today.

**What I built**
- `sim/fit.py`: `fit(data_dir)` returns `arrival_rates` (λ_p = arrivals in period p ÷ (distinct days × 30)), and `service_mu` and `service_sigma` (lognormal MLE, σ with divisor n). Running it wrote `sim/params.json`: 15 days, 4,471 service times, μ ≈ 0.3055, σ ≈ 0.5523.
- `sim/simulator.py`: `simulate_period(...)` as specified.
  - Event order per instant: departures (server 1 then 2), then arrivals (balk or join), then the Server 1 check, then the Server 2 check.
  - Each check runs only when its trigger fires (the server was freed, or a customer joined), as the description states.
  - Fixed arrivals and fixed service are used when given; otherwise they are simulated from the fitted model.
  - Remaining service for in-progress customers uses the conditional lognormal formula.
  - `params.json` is loaded once at import; nothing reads `data/` at call time.
- `tmp/test_sim.py`: debug tests only, not validation.
  - A hand-worked scenario (arrivals 0–8, all services 10 min) matches exactly: the full event list, y1 = 13.0, y2 = 1/3, n_balk = 2, and the end state.
  - Default ids, a departure at `t_start`, and mid-period windows run correctly.
  - The conditional remaining-service draw always exceeds the elapsed time.

**Things to know**
- Because the Server 2 check only runs on triggers, a starting state with Server 2 idle and five or more waiting is not corrected until the next join or Server 2 departure. This follows the description as written.
- I did not run any validation (no PIT, KS, or event-log comparisons), per CLAUDE.md.

READY FOR REVIEW