Rebuilt the model for the updated System description. The only difference was the threshold in *Choice of the next customer*, rule 1.

**Comparison with CLAUDE.md (read from disk this turn):**
- Rule 1 now reads: "if that customer's waiting time at time t, w = t minus its arrival time, satisfies w ≥ 5 − 0.5 × n_S, where n_S is the number of Standard customers waiting at time t, counting the customer itself (n_S is taken before that customer is removed from the queue). The threshold 5 − 0.5 × n_S is never negative…"
- Previously rule 1 was a fixed "at least 5 minutes". The model had the fixed threshold.
- All other lines (Logic, arrival handling, service, rules 2–3, processing order, window start, outputs, input models 1–3, interface) match the model as built. The fit is unchanged, and `params.json` was regenerated with the same values.

**What changed in `sim/simulator.py`:**
- The departure rule now counts all waiting Standard customers (`n_S`, before removal), and uses threshold `max(0, 5 − 0.5 × n_S)`. The `max(0, …)` clamp follows the "never negative" wording; for `n_S ≥ 10` the condition always holds since `w ≥ 0`.
- The old early-exit scan was removed so the full count is taken.

**Tests (`tmp/smoke_test.py`, all pass):**
- The original rule 1 and rule 2 checks still pass.
- New threshold checks: with `n_S = 2`, a Standard waiting exactly 4 min is taken over a waiting Premium; at 3.9 min the Premium is taken. With `n_S = 10`, a Standard with zero wait is taken.
- One of my new test cases initially failed because I had set up the wait incorrectly. That was a bug in the test, which I fixed; the simulator was not changed for it.

I did not run any comparison against history.

READY FOR REVIEW — Rule 1 now uses the threshold 5 − 0.5 × n_S (clamped at 0, counting the waiting Standard customers before removal). Nothing else in the System description changed. Smoke tests pass, including new threshold checks.

Files read this turn: `CLAUDE.md`; `sim/simulator.py` (lines 1–20 and 150–189). Also ran `tmp/smoke_test.py` and `sim/fit.py`, which read `data/history.jsonl`.