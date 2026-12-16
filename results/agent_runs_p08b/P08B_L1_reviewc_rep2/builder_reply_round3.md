The arrival rates are now per half-hour period, and the model has been refit and runs. The changes are limited to the arrival-rate parts of `fit.py` and `simulator.py`.

**What changed**

- **`sim/fit.py`**: `lambda_P` and `lambda_S` are now lists of 16 rates. Each rate is the number of calls in that period (balked calls included, counted by the period of the record) divided by `days × 30`. I replaced the old 480-minute constant with a 30-minute period length, and updated the module docstring to match. The service-time fit is unchanged.
- **`sim/simulator.py`**: the arrival rates are taken at the simulated `period`, `lam = lambda_P[period]` and `lambda_S[period]`. The exponential draw, the merge and the numbering of new callers are unchanged, so the random-number sequence is unchanged in structure.
- Nothing else was touched.

**Fitted parameters** (`sim/params.json`, from `data/`, 15 days)

- `lambda_P`: 0.167 to 0.449 calls/min across periods (1978 Premium calls in total).
- `lambda_S`: 0.249 to 0.596 calls/min across periods (3151 Standard calls in total).
- `mu` = 0.99662, `sigma` = 0.52986, from 4858 service requirements.

**Run check**

I ran `simulate_period` once with `record=True` on the first recorded state with a busy agent or a queue (day 1, period 1), using `tmp/run_once.py`. It returned `y`, 45 events, and `state` and `inputs` in the required format. I did not compare the outputs with the recorded ones.

**Files read since my last message:** `CLAUDE.md`, `sim/fit.py`, `sim/simulator.py`. Also `data/history.jsonl`, read by `sim/fit.py` when run on `data/` and by `tmp/run_once.py` to pick the test state.

READY FOR REVIEW