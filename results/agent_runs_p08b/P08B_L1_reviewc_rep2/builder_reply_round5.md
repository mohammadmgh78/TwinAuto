The rebuild is done. Only the dispatch rule 1 changed in `sim/simulator.py`. `sim/fit.py` was not changed, because the change does not concern fitting.

**Files read since my last message:**
- `CLAUDE.md` (from disk)
- `sim/fit.py`
- `sim/simulator.py`
- `data/history.jsonl`: first line only, to get the state for the single test run

**What changed in `sim/simulator.py`:**
- Added the constant `_STANDARD_PATIENCE_ALONE = 5.0`. The existing `_STANDARD_PATIENCE = 2.0` is now used only for the joint condition.
- In `dispatch`, rule 1 now takes `S*` if it has waited at least 5 minutes, or if it has waited at least 2 minutes while `P*` has also waited at least 2 minutes. `P*` is required to exist for the joint case. If no Premium caller is waiting, rule 1 does not apply and rule 3 gives `S*`.
- Rules 2 and 3 and the agent order are unchanged. Both are now written against `p_star`, which is the same caller as the old `min(premium, ...)`.
- Times are compared with the 1e-6 tolerance.

**Runs:**
- `python sim/fit.py data` ran and saved `sim/params.json`. It gives 15 days, `mu` ≈ 0.99662, `sigma` ≈ 0.52986, 1978 Premium and 3151 Standard calls, and 4858 service times.
- `simulate_period` ran once on the first recorded state with `record=True`, using the script `tmp/run_once.py`. It returned `y`, `events`, `state` (keys `next_id`, `queue`, `servers`) and `inputs` (keys `arrivals`, `service`) in the required format. I did not compare the outputs or events with the recorded values, as the rules require.

READY FOR REVIEW