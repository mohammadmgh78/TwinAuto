# Logic fixer log

## Round 1 (validation report round1)

**What was wrong**
1. Bookkeeping (state, 1800 steps): `start()` reset the join time (`q`) of every caller still waiting to the start time, so waiting callers' join times and waits were wrong after each start. The description says a caller's wait runs from its own joining time. Fix: removed that loop in `sim/simulator.py` (`_Run.start`). This is a bug in how the code follows the rule; `description.md` unchanged for it.
2. C1 for Agent 3 (110 mismatches): the code let Agent 3 take a caller only when 4 or more were waiting. The recorded starts show that Agent 3, free after a call ended less than 10 minutes earlier, takes a waiting caller with any queue length (every recorded decision in the 0–10 minute bins was a start; in the 10+ minute bins it starts only with 4 or more waiting). The description's rule disagrees with what happened, so the recorded events were followed. No surrogate was provided for c1 or c2.

**What I changed**
- `sim/simulator.py`: removed the join-time reset in `start()`; added `RECENT_WINDOW = 10.0` and `agent3_on_phones(t)` (Agent 3's last completion, from `today` or from the window, is less than 10 minutes before `t`); dispatch rule 3 now starts Agent 3 when the queue is not empty and (4 or more waiting, or `agent3_on_phones`); the window tracks Agent 3's completions in `self.last3`.
- `description.md`: rewrote the Agent roles sentence and dispatch rule 3 to say what the code now does. Nothing else changed (input models, headings, "Changes from the previous version" untouched).
- `sim/fit.py`, `sim/params.json`: not changed.

**Counts of the last check** (`python check_logic.py`, 2 runs in total)
- C1 start or wait: 4986 checked, 0 mismatches
- C2 which caller: 3944 checked, 0 mismatches
- C3 which server: 3944 checked, 0 mismatches
- timing: 7872 steps, 0 mismatches
- state bookkeeping: 7872 steps, 0 mismatches
- steps with a mismatch: 0 (of 7872); no simulator errors

Summary: bookkeeping bug fixed; Agent 3 dispatch rule corrected to the 10-minute recent-call rule (and the 4-caller rule kept); description updated for the rule change; step replay is clean.

