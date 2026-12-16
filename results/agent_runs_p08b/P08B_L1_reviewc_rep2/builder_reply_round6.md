The 1.64 Premium-wait threshold is in place. `fit.py` needed no change, and both required runs completed.

**Files read since my previous message:**
- `C:\TwinAutoRuns\P08B_L1_reviewc_rep2\builder\CLAUDE.md`
- `sim/simulator.py`
- `sim/fit.py`
- `data/history.jsonl`, first line only, read by my test script `tmp/run_once.py`

**Changes:**
- `sim/simulator.py`:
  - Added the constant `_PREMIUM_WAIT_FOR_STANDARD = 1.64`.
  - In dispatch rule 1, the Premium-wait test for `S*` on its 2-minute condition now uses `_PREMIUM_WAIT_FOR_STANDARD` instead of `_STANDARD_PATIENCE`, with the same `≥` and 1e-6 tolerance.
  - The 5-minute condition on `S*`, the 2-minute condition on `S*`, rules 2 and 3, and the agent order are unchanged. The `_STANDARD_PATIENCE` constant is still used for the 2-minute `S*` test.
- `sim/fit.py`: no change. The Premium-wait threshold is a dispatch rule, not an input model.

**Runs:**
- `python sim/fit.py data` ran once and saved `sim/params.json`. It estimated 15 days, 1978 Premium and 3151 Standard calls, and 4858 service times. `mu` is 0.9966 and `sigma` is 0.5299.
- `simulate_period` ran once on the first recorded state with `record=True`, using `tmp/run_once.py`. It returned `y`, `events` (37 entries), `state` (keys `next_id`, `queue`, `servers`) and `inputs` (keys `arrivals`, `service`, with 13 arrivals) in the required format. `y` was `(0.0, 0.0, 0.0, 0.0)`. That is expected for a period that starts empty, where every caller starts at once. I did not compare outputs with the history.

READY FOR REVIEW