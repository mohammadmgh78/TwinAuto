The first build is done: `sim/fit.py`, `sim/simulator.py` and `sim/params.json` are in place, and the single run of `simulate_period` returned the required format.

**Files read since my last message:** `CLAUDE.md` (Read tool, in this folder). `data/history.jsonl` was read by `sim/fit.py` (for the parameter estimates) and, for the single test run, its first line via `tmp/run_once.py`. I did not read `data/events.csv`.

**What I built**

- **`sim/fit.py`**: `fit(data_dir)` reads `history.jsonl` in the given folder and returns:
  - `arrival_rate`: 16 values, one per period. Each is the arrivals counted in that period divided by (number of days observed in that period × 30 min), in jobs per minute.
  - `service`: for each type A, B, C, the maximum-likelihood `mu` and `sigma` of the log service times in `starts`, pooled over all technicians and days.
  - Running the file as a script writes `sim/params.json`. The fitted values are in that file.
- **`sim/simulator.py`**: `simulate_period` is an event-driven simulation of the window `[t_start, t_stop)`.
  - Dispatch: free technicians are offered work in order 1, 2, 3. A technician takes the longest-waiting type-C job it can do, otherwise the longest-waiting job it can do. Ties go to the lower id.
  - Event order: completions before arrivals at the same instant, and dispatch after every event. Dispatch is also applied to the given state at `t_start`.
  - Arrivals: given lists are used as-is, skipping those before `t_start`. Otherwise they are generated as a Poisson process with the period's rate over the window, with ids `next_id+1, …`.
  - Service: given lists are used in order, then lognormal draws. In-progress jobs with no `total` get the conditional draw by inverse CDF.
  - Outputs: `y1`–`y4` as specified. `y4` is the exact integral of the queue length, computed between events.
  - `record=True` returns `events`, `state` (with `elapsed` and `total` filled in at `t_stop`) and `inputs`.
  - Parameters are loaded once at import from `sim/params.json`. The simulator reads no files at call time, and all randomness comes from `rng`.

**Choices I made where the description was open**

- The `today` field is not used. No rule in the description depends on earlier history.
- `y3` counts waits strictly greater than 15 + 1e-6 minutes, to avoid floating-point noise at exactly 15.
- `y1` uses arrival time for the wait, as the logic states. The `q` field is not used for waits.
- Fitted `sigma` uses the maximum-likelihood form (divide by n, not n−1). Zero service times, if any, are excluded from the log-fit.

**Test run:** `tmp/run_once.py` ran `simulate_period` on the first recorded state in `history.jsonl`, with `fixed` set to `None` and `record=True`. It returned `y`, `events`, `state` (keys `next_id`, `queue`, `servers`) and `inputs` (keys `arrivals`, `service`) in the required format. I did not compare its outputs or events with the recorded ones.

READY FOR REVIEW