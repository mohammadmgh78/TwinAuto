The model is built in `sim/`. It runs, and its debug tests pass. I did not validate it against the history.

**Files read since my previous message:** `CLAUDE.md` (re-read from disk at the start of this build). `data/history.jsonl` was read only by `sim/fit.py` and `tmp/check_inputs.py`, to estimate the parameters and check the input fits. I did not open `data/events.csv`.

**Rebuild check:** This was a first build, so there was no prior model to compare against. `sim/` and `tmp/` were both empty when I started, so there were no earlier rules or parameters to carry over.

**What I built**

- `sim/fit.py`: `fit(data_dir)` estimates:
  - Arrival rates per type and period: count / (n_days × 30), with n_days = 15 distinct days.
  - Lognormal service parameters: μ = mean(ln s) = 0.98872, σ = std(ln s, ddof=0) = 0.46956, over 4,574 requirements.
  - It writes `sim/params.json` when run as a script.
- `sim/params.json`: the fitted parameters from `data/`.
- `sim/simulator.py`: `simulate_period(...)` implements the stated logic:
  - Arrivals go to the lowest-numbered idle agent, otherwise join the queue.
  - Choosing rules: a Standard customer waiting at least 5 minutes goes first, then the earliest Premium, then the earliest Standard.
  - At each instant, completions are processed in agent order before arrivals, and Premium goes before Standard on ties.
  - `y1`/`y2` count only customers who start service inside the window.
  - With `record=True`, it returns the events and the end state.

**Interpretations I made where the description is silent**

- Customer ids: if both `fixed` arrival lists are given, ids are positions over the whole period. Otherwise, ids are numbered from 0 at `t_start`, including fixed arrivals in that window.
- Random draws in order: residual services for agents 1–3 first, then simulated arrivals (Premium, then Standard), then service draws at each start.
- The fixed service list is consumed in order of service starts.
- A residual `total − elapsed` is clamped at 0. This only matters for inconsistent input states.

**Input-model checks (inputs only, not outputs):**

- Arrivals: the dispersion index (variance/mean of counts across days) per period ranges from about 0.5 to 1.6 for both types. That is consistent with Poisson, but each period has only 15 days, so the estimate is noisy.
- Service: KS test of ln(s) against the fitted normal gives D = 0.0072, p = 0.97. The lognormal family fits well.

**Debug tests (`tmp/test_sim.py`):** These use made-up inputs only and all pass.

- Rule 1: a Standard waiting 9 minutes is served first.
- Rule 2: with the Standard waiting 2 minutes, the Premium is served first.
- Rule 3: the Standard is served when no Premium is waiting.
- Tie-breaking and departure order at the same instant.
- Input state with a fixed total, window bounds, and the end state.
- 200 random runs: event ordering, one arrival/start/departure per customer, the end-state ids match the events, and no idle agent while a customer waits.

READY FOR REVIEW

Summary: `sim/fit.py`, `sim/simulator.py` and `sim/params.json` are new. The debug tests and input checks are in `tmp/`.