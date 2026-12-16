The rebuild is done. The change is limited to how `fit()` reads `history.jsonl`, and `sim/simulator.py` is untouched.

**What changed in `sim/fit.py`**
- `fit()` no longer reads `history.jsonl` unconditionally at the top. The read moved into the `else` branch, which runs only when `events.csv` has no `type` column.
- When `events.csv` has a `type` column, `history.jsonl` is not opened at all.
- The day-clock rule and the MLE for `mu_k` and `sigma_k` are unchanged. The arrival-rate fit is unchanged.

**Checks run**
- `python sim/fit.py data` ran and saved `sim/params.json`. Arrival rates per period range from 0.091 to 0.287 jobs/min. Lognormal parameters: A (mu 2.011, sigma 0.470), B (mu 2.468, sigma 0.649), C (mu 1.637, sigma 0.475).
- `simulate_period` ran once on the first recorded state in `history.jsonl` (day 1, period 0), with `record=True` and no fixed inputs. It returned `y`, `events`, `state` and `inputs` in the required format. I did not compare any of these outputs with the recorded values. The test returned `y = (0, 0, 0, 0)` with 6 events; that is the model's output and I have not judged it.

**Files read since my previous message**
- `CLAUDE.md` (from disk)
- `sim/fit.py` (before the edit)
- `data/events.csv` (read by `fit.py` during the fit run)
- `data/history.jsonl` (first line only, by `tmp/run_check.py`)

I also wrote `tmp/run_check.py`, which is the test script for the single `simulate_period` run.

READY FOR REVIEW