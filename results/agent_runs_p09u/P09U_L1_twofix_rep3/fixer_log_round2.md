# Logic fixer log

## Round 1 fixes

**Faults found (validation report round1: C1 110 mismatches, state bookkeeping 1800 mismatches; stage 1 not passed)**

1. Bookkeeping: `_Run.start()` reset the queue-joining time `q` of every caller still waiting to the start time. A caller's `q` must stay the time it joined the queue. Fixed: the reset is removed.
2. C1 (Agent 3): the code let Agent 3 start a caller only when 4 or more callers waited. The recorded events show that Agent 3, when free, also takes a single caller who arrives (or is waiting) while Agents 1 and 2 are busy, if the last call ended on Agent 3 less than 10 minutes earlier. From the data (tmp analysis of events.csv, per day, completions carried across periods): with one caller waiting, Agents 1 and 2 busy, Agent 3 free, the real start rate is 100% when the time since Agent 3's last completion is under 9.5 minutes (about 150 cases), 0% from 10.0 minutes on (cases at 10.03, 10.16, 10.41 min did not start). The cutoff is taken as 10 minutes. With no call ended on Agent 3 earlier that day, Agent 3 does not start (0 of 149 cases).

**Changes**

- `sim/simulator.py`:
  - `start()`: removed the reset of the waiting callers' queue-joining time.
  - new constant `GRACE_3 = 10.0`, new method `agent3_on_phones(t)`, and `dispatch()` step 3 now starts a caller on Agent 3 when it is free and the queue is not empty and (4 or more waiting, or `agent3_on_phones(t)`).
  - `last_end3` is set at each Agent 3 `depart`, and at `t_start` taken from `state['today']['servers'][2]['last_completion']` (None if no call ended on Agent 3 earlier today).
- `description.md`: rule 3 of the dispatch rules and the paragraph *Agent 3 after a call ends* rewritten to state the 10-minute rule and its start-of-window behaviour. No other part changed.
- No surrogate was used (the description names none). `sim/fit.py` and `sim/params.json` unchanged.

**Last check (check_logic.py, run 1 of 10)**

| Component | Checked | Mismatches |
|---|---|---|
| C1 start or wait | 4986 | 0 |
| C2 which caller | 3944 | 0 |
| C3 which server | 3944 | 0 |
| timing | 7872 (steps) | 0 |
| state bookkeeping | 7872 (steps) | 0 |

Steps with a mismatch: 0 of 7872 (errors: none reported).
