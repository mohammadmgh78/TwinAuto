The rebuild is done. The only change was the Standard priority threshold in dispatch rule 1, from 5 minutes to 2.

**Files read since my last message:**
- `C:\TwinAutoRuns\P08B_L1_reviewc_rep2\builder\CLAUDE.md`
- `sim\simulator.py`
- `sim\fit.py`
- `data\history.jsonl`: `tmp/run_once.py` read only its first line (the test state)
- `sim\params.json`: not read; `fit.py` overwrote it

**What changed**
- `sim/simulator.py`, line 15: `_STANDARD_PATIENCE = 5.0` is now `2.0`, with the comment "minutes (dispatch rule 1)". The rule 1 test is `(t - s_star['arr']) >= _STANDARD_PATIENCE - _TOL`, so it already uses a 1e-6 tolerance and now fires at 2 minutes. Rules 2 and 3 and the agent order are untouched.
- `sim/fit.py`: no change. The threshold only affects dispatch, and the fitting rules are unchanged.

**What I ran**
- `python sim/fit.py data`: fitted and saved `sim/params.json`. Fitted values: `mu` 0.99662, `sigma` 0.52986, 15 days, 1978 Premium and 3151 Standard calls, 4858 service requirements.
- `tmp/run_once.py`: called `simulate_period` once on the first recorded state (day 1, period 0), with `record=True`, `fixed` both `None`, and `np.random.default_rng(1)`. It returned `y`, `events` (37), `state` (keys `next_id`, `queue`, `servers`) and `inputs` (keys `arrivals`, `service`; 13 arrivals). The format matches the interface. The `y` values were all 0.0 for this single run; I did not compare them with the history, as the instructions require.

READY FOR REVIEW