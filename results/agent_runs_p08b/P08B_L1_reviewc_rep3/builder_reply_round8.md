The rebuild is done: the Premium override threshold in the model is now 8 minutes, down from 12.

**Changed**
- `sim/simulator.py`:
  - `_PREMIUM_PATIENCE` changed from 12.0 to 8.0.
  - The comment on the rule 1 line now says "at least 8 minutes".
- Nothing else changed. Rules 2 to 4, the tolerance of 1e-6, the 2.1-minute Standard threshold, and the balk thresholds (8 Premium, 5 Standard) are as before. `sim/fit.py` is unchanged because the change only affects dispatch logic.

**Run**
- `sim/fit.py` on `data/` ran and rewrote `sim/params.json`. It gives 15 days, 1,978 Premium and 3,151 Standard calls, 4,858 service requirements, and lognormal `mu` ≈ 0.99662 and `sigma` ≈ 0.52986.
- One `simulate_period` call on the first recorded state (day 1, period 0), with `record=True` and the fitted inputs, ran without error. It returned `y`, `events` (37 events), `state` (keys `next_id`, `queue`, `servers`) and `inputs` (keys `arrivals`, `service`) in the required format. The scratch script is `tmp/smoke_run.py`.

I did not compare outputs or events with the recorded history.

**Files read since my last message**
- `CLAUDE.md` (from disk, including the "Changes from the previous version" subsection)
- `sim/simulator.py`
- `sim/fit.py`
- `data/history.jsonl`: read by `fit.py` during the fit, and the first line read by `tmp/smoke_run.py` for the state

READY FOR REVIEW