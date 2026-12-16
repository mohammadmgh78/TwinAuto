The rebuild changed only the dispatch rule in `sim/simulator.py`. `sim/fit.py` is unchanged, because the new rule does not affect any input model.

**What changed in `sim/simulator.py`**
- Added `_PREMIUM_PATIENCE = 12.0`.
- Dispatch now checks rules in this order:
  1. If the oldest waiting Premium caller has waited at least 12 minutes (tolerance 1e-6), take that Premium caller.
  2. Otherwise, if the oldest Standard caller `S*` has waited at least 2.1 minutes, take `S*`.
  3. Otherwise, if any Premium caller is waiting, take the oldest Premium caller.
  4. Otherwise, take `S*`.
- The tie-breaking (earliest arrival, then lower id) and the one-pass loop over agents 1, 2, 3 are unchanged. The rest of the file is untouched.

**Run checks**
- `python sim/fit.py data` ran and saved `sim/params.json`. It reports 15 days, 1978 Premium and 3151 Standard calls, and 4858 service records. Fitted `mu` is 0.99662 and `sigma` is 0.52986.
- One `simulate_period` call on the first state in `data/history.jsonl` (`period` from that record, default window, `record=True`) returned `y`, `events`, `state` (`next_id`, `queue`, `servers`) and `inputs` (`arrivals`, `service`) in the required format. This was a format check only. I did not compare outputs or events with the recorded values.
- The check script is `tmp/check_once.py`. To run it I read the first line of `data/history.jsonl`.

**Files read since my last message**
- `CLAUDE.md` (from disk)
- `sim/simulator.py`
- `sim/fit.py`
- `data/history.jsonl` (first line only, for the one-run check)

READY FOR REVIEW