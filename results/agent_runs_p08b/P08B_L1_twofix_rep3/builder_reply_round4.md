The rebuild is done: arrival rates are now one per class per half-hour period, in `sim/fit.py` and `sim/simulator.py`. Nothing else was changed.

**Files read since my last message:** `CLAUDE.md` (from disk), `sim/fit.py`, `sim/simulator.py`, `data/history.jsonl` (first line only, for the check run in `tmp/run_once.py`; `fit.py` also reads all of it).

**What changed**

- `sim/fit.py`:
  - `lambda_P` and `lambda_S` are now lists of 16 values. Each is the number of calls of that class in period `p` (balked calls included), divided by (distinct days × 30 min).
  - The period is taken from each record's `period` field.
  - The module constant changed from 480 to 30 minutes, and the module docstring was updated to match.
  - The `n_days`, `n_calls`, `n_service`, `mu` and `sigma` fields are unchanged.
- `sim/simulator.py`:
  - `lam` now holds the per-period lists.
  - When `fixed['arrivals']` is `None`, each class's exponential inter-arrival draws use the rate `lam[cls][period]` for the current period. The rest of the arrival logic is as before.

Nothing else was touched. The dispatch, service, remaining-service and output logic is as it was.

**Runs**

- `python sim/fit.py data` ran and saved `sim/params.json`. Fitted rates are in calls per minute for each period; `mu` is 0.9966, `sigma` is 0.5299, from 15 days.
- `tmp/run_once.py` ran `simulate_period` once on the first recorded state with `record=True` and `fixed` set to `None`. It returned `y`, `events` (37 entries), `state` (keys `next_id`, `queue`, `servers`) and `inputs` (keys `arrivals`, `service`; 13 arrivals). The returned `y` was `(0.0, 0.0, 0.0, 0.0)`. I did not compare it with the recorded outputs, as the task requires.

READY FOR REVIEW