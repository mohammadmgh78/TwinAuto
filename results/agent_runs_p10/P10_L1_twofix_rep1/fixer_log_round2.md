# Logic fixer log

## Round 1

**Fault 1 (state bookkeeping).** When a repair ended, `simulate_period` appended the finished job back to the queue (with `q` = completion time), so a job that had left the shop was offered again and started again. Fix: the job leaves the shop at the end of its repair; nothing is appended.

**Fault 2 (C1, start or wait).** The description has every free technician start a job it can serve at once. The recorded events show a technician that has worked a continuous spell of 60 minutes or more waits 15 minutes after its repair ends before it takes the next job (with a spell under 60 minutes it always starts at once, and after 15 minutes idle it always starts). Found by tabulating the decisions with less than 15 minutes idle against the length of the continuous spell (contiguous busy time since the technician last became idle): starts all below 59.47 min, waits all above 60.29 min, on the 1,523 decisions. Fix: break rule in `sim/simulator.py` (`REST_AFTER` = 60, `REST_LEN` = 15). A break starts at the end of the repair that ends a spell of 60 min or more; the technician takes no job until break end, and the break end is an event for dispatch. The spell and break state at `t_start` are worked out from `today` (`_from_today`). `description.md` is updated in "Working time and breaks" and in "Dispatch rule".

**Counts of the last check** (`python check_logic.py`, run 2 of at most 10):

| Component | Checked | Mismatches |
|---|---|---|
| C1 start or wait | 1523 | 0 |
| C2 which job | 1245 | 0 |
| C3 which server | 1245 | 0 |
| timing | 2518 | 0 |
| state bookkeeping | 2518 | 0 |

Before the fixes (validation report): C1 132, C3 5, bookkeeping 1220 mismatches. After fault 1 only (run 1): C1 281, C3 49, bookkeeping 0.

No surrogate was used (none provided for c1 or c2). `sim/fit.py` and `sim/params.json` are unchanged.
