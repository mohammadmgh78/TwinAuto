# Logic fixer log

## Round 1 (validation report round1)

**What was wrong**

1. Bookkeeping (1800 mismatches). `_Run.start()` in `sim/simulator.py` reset the queue-join time `q` of every caller still waiting whenever a caller started service. The description says a caller joins the queue at its arrival and keeps that time. Removed the reset.
2. C1 for Agent 3 (110 mismatches). The recorded events show that Agent 3 does not go to the back office at once when the queue is empty. It stays on the phones for 10 minutes after a call ends and starts a caller who arrives in that time (for queues of 1 to 3). From the events, the decisions split cleanly on the time since Agent 3's last completion: starts at 9.45 min or less (290 starts), no starts at 10.03 min or more (579 declines), with 0 starts when Agent 3 had no completion today (463 declines). The code (and the description) had the back-office move at once. The description's rule disagrees with what happened, so the rule was changed to follow the recorded events.

**What was changed**

- `sim/simulator.py`: removed the `q` reset in `start()`. Added `AGENT3_GRACE = 10.0`, `_last_completion_today()` (reads the last completion of server 3 from `today['completions']`), `_Run.last_comp3` (set at `t_start` and at each depart on server 3), `_Run.on_phones(t)`. Dispatch rule 3 now starts Agent 3 when it is free and either 4 or more callers wait, or it is on the phones and at least one caller waits.
- `description.md`: rewrote the Agent roles paragraph, the Agent 3 after a call ends paragraph and dispatch rule 3; added an "Agent 3 at t_start" paragraph. Input models, headings and "Changes from the previous version" unchanged.

**Counts of the last check (`python check_logic.py`, run 2 of 10)**

| Component | Checked | Mismatches |
|---|---|---|
| C1 start or wait | 4986 | 0 |
| C2 which caller | 3944 | 0 |
| C3 which server | 3944 | 0 |
| timing | 7872 (steps) | 0 |
| state bookkeeping | 7872 (steps) | 0 |

Steps with a mismatch: 0 of 7872. Outputs y1 to y4 for all 240 recorded periods, run from the recorded state and inputs: match the recorded values (max abs difference 3.6e-15).

