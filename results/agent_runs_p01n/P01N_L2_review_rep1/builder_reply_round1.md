The model is built in `sim/`, and the parameters are fitted and saved. I have not validated it against the history. It is ready for review.

Files read since my last message: `CLAUDE.md` (re-read from disk). Scripts also read `data/history.jsonl` (the fit and the input check) and `sim/params.json` (the input check). I did not open `data/events.csv`.

**Rule comparison:** `sim/` did not contain any model code, so this is a fresh build. Every rule in the System description is implemented as written. The dispatch step, the server 2 threshold of 5, the capacity of 8, the event ordering, and the outputs and state format all follow the spec text.

**What I built**
- `sim/fit.py`: `fit(data_dir)` reads `history.jsonl` only.
  - `lam[p]` = arrivals in period `p` / (number of days × 30).
  - `mu` = number of service requirements / their sum.
  - Running it as a script writes `sim/params.json`.
- `sim/simulator.py`: `simulate_period(...)` with the required signature. It loads `params.json` once at import and uses only the supplied `rng`.
- `sim/params.json`: `mu` = 0.63428 per minute, and 16 rates, from 0.27 to 1.14 customers per minute.

**Interpretation choices** (the spec left these open; each is easy to change)
- The initial dispatch on the given state runs once at `t_start`, only when `t_stop > t_start`.
- Simulated arrivals are generated up to minute 30. Those at or after `t_stop` are dropped.
- Residual service for an in-service customer with `total = None` is drawn even when `t_stop == t_start`, so the returned state is filled in.
- `y2` is computed from each server-2 customer's busy interval, clipped to the window.

**Debug checks** (`tmp/debug_sim.py`, made-up inputs only)
- Ran 200 heavy-load runs and several fixed-input and partial-window runs.
- Replayed each run's events to confirm the capacity limit, the server 1 and 2 start rules, balking only at 8 in system, time ordering, and bookkeeping. All passed.
- Confirmed that a customer with zero remaining service departs at `t_start`, and that `t_stop == t_start` processes nothing.

**Input-family check** (`tmp/input_fit_check.py`, recorded inputs only, nothing replaced)
- Service requirements: the exponential family fits poorly. KS statistic 0.248 with p ≈ 1.5e-242. Mean 1.577 matches 1/mu, but the shape does not.
- Arrivals: the within-period gaps are consistent with an exponential at each period's rate. No period has KS p < 0.05 (lowest p = 0.08, period 14).

READY FOR REVIEW