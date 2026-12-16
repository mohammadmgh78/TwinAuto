The rebuild is done. I changed only the parts of `sim/fit.py` and `sim/simulator.py` that the three "Changes from the previous version" bullets concern.

**What changed**

- **`sim/fit.py`**
  - Calls are counted per class and per half-hour period, using the `period` field of each history record. Balked calls are included.
  - `lambda_P` and `lambda_S` are now lists of 16 rates, each calls ÷ (days × 30).
  - The old per-day constant `_PERIOD_MINUTES = 480` is replaced by `_HALF_HOUR_MINUTES = 30` and `_N_PERIODS = 16`.
  - `n_calls` is still reported, as per-class totals summed over the periods.
  - The module docstring is updated to match.
- **`sim/simulator.py`**
  - The rate lookup is now `lambda_P[period]` and `lambda_S[period]`.
  - The arrival-window bullet needed no code change. The existing loop already draws from `t_start` and stops at `t_stop`, so I left it as it was.
- Nothing else in either file was touched.

**Checks run**

- `sim/fit.py` ran on `data/` and saved `sim/params.json`. It reports 15 days, 1978 Premium and 3151 Standard calls, and `mu` = 0.9966, `sigma` = 0.5299.
- `simulate_period` ran once on the first recorded state (day 1, period 0) with `record=True`. It returned `y`, `events`, `state` and `inputs` in the required format. The `y` values were all 0.0, which I have not examined, since validation is not my job here.
- I did not compare outputs or events with the recorded values.

I wrote the single-run script to `tmp/run_once.py`.

**Files read since my previous message:** `CLAUDE.md`, `sim/fit.py`, `sim/simulator.py`.

READY FOR REVIEW