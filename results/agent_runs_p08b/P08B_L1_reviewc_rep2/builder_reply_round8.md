The rebuild is done. The only change was the Premium threshold in dispatch rule 1, from 2 to 1.64 minutes.

**Files read since my last message:**
- `CLAUDE.md` (from disk)
- `sim/simulator.py`
- Glob listing of `sim/*`
- Via script: `sim/fit.py` (imported and run, not read), and the first line of `data/history.jsonl` (for the test state)

**What changed**
- `sim/simulator.py` line 16: `_PREMIUM_WAIT_FOR_STANDARD` is now `1.64` (was `2.0`). This is the constant used in dispatch rule 1 (`w_s >= 2 and P* waited >= 1.64`).
- Unchanged: `_STANDARD_PATIENCE = 2.0`, `_STANDARD_PATIENCE_ALONE = 5.0`, rules 2 and 3, agent order, and all other code.
- `sim/fit.py`: no change. The threshold is a dispatch rule, not a fitted parameter, so the fit does not depend on it.

**Runs**
- `fit('data')` ran once and wrote `sim/params.json`.
- `simulate_period` ran once on the first recorded state from `data/history.jsonl` with `record=True`, using `rng = default_rng(1)` and drawn arrivals and service. It returned `y`, `events`, `state` and `inputs` in the required format. The output was `y = (0, 0, 0, 0)`, which I have not checked, since validation is out of scope. The scratch script is `tmp/run_once.py`.

READY FOR REVIEW