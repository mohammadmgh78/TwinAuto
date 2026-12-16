Rebuild is done. I changed two parts of `sim/fit.py` and left `sim/simulator.py` untouched. The queue change needed no code edit: the simulator already drops a job when its repair ends and never re-queues it.

**Changes in `sim/fit.py`**
- **Input model 1 (arrival rates):** the rate for period `p` is now the count of `arrive` rows in `data/events.csv` with that `period`, divided by (number of distinct `day` values in `events.csv` × 30). The old count from `history.jsonl` is gone.
- **Input model 3 (repair times):** each repair time is the `depart` time minus the `start` time for the same (day, id, server), both shifted by 30 × `period`. Jobs with no `depart` row are skipped. `mu_k` and `sigma_k` are still the mean and divisor-n standard deviation of `ln(s)`.
- **Job type:** `events.csv` has no type column, so the type for each (day, id) comes from the `arrivals` entries in `history.jsonl`. This is the one place the history is still used for the repair-time fit. If a job has no arrival record, `fit` raises an error.
- I added a `csv` reader helper and updated the module docstring to match.

**Checks run**
- `python sim/fit.py data` ran and wrote `sim/params.json`. The first run failed because `arrive` rows have an empty `server` field. I fixed that by keying only `start` and `depart` rows, and the second run succeeded.
- `tmp/run_once.py` called `simulate_period` on the first recorded state (day 1, period 0) with `record=True`. It returned `y`, `events`, `state` (`next_id`, `queue`, `servers`) and `inputs` (`arrivals`, `service`) in the required format. I did not compare the outputs with the recorded values.

**Files read since my last message:** `C:\TwinAutoRuns\P10_L1_reviewc_rep1\builder\CLAUDE.md`, `C:\TwinAutoRuns\P10_L1_reviewc_rep1\builder\sim\fit.py`, `C:\TwinAutoRuns\P10_L1_reviewc_rep1\builder\sim\simulator.py`, and `C:\TwinAutoRuns\P10_L1_reviewc_rep1\builder\data\history.jsonl` (read by `tmp/run_once.py` for the single test state).

READY FOR REVIEW