Stage 1 now passes on my last check: every component has zero mismatches. I made two logic fixes, one code and one rule, and updated `description.md` and `log.md` to match.

**Files read since my previous message:** `log.md` (Read tool). Earlier in this turn I read `CLAUDE.md`, `report.md`, `description.md`, `sim/simulator.py`, `sim/fit.py`, `sim/params.json`, `check_logic.py`, `check/report.md`, `check/mismatches.csv`, and the data files `data/events.csv` and `data/history.jsonl` (through analysis scripts I wrote in `tmp/`).

**What was wrong**

1. **State bookkeeping (1800 mismatches):** `start()` reset the queue-joining time of every caller still waiting, so their wait and `q` were wrong. I removed that reset.
2. **C1 decisions (110 mismatches):** the code let Agent 3 start a caller only when 4 or more were waiting. The recorded events show that when Agent 3 is free, Agents 1 and 2 are busy, and one caller is waiting, Agent 3 takes the call if its last call ended less than about 10 minutes earlier. Across the data, the start rate is 100% below about 9.5 minutes and 0% from 10 minutes on. The cutoff is set at 10 minutes. With no call ended on Agent 3 earlier that day, it does not start.

**Changes**

- `sim/simulator.py`: removed the queue-time reset in `start()`. Added `GRACE_3 = 10.0` and `agent3_on_phones(t)`. `dispatch()` step 3 now starts a caller on Agent 3 when it is free, the queue is not empty, and either 4 or more are waiting or it is within the grace window. `last_end3` is updated at each Agent 3 departure and initialised at `t_start` from `state['today']['servers'][2]['last_completion']`.
- `description.md`: rewrote dispatch rule 3 and the paragraph *Agent 3 after a call ends* to state the 10-minute rule. Nothing else changed.
- `log.md`: appended the faults, the changes and the last check.
- No surrogate was used, since the description names none. `sim/fit.py` and `sim/params.json` are unchanged.

**Last check (`check_logic.py`, run 1 of 10)**

| Component | Checked | Mismatches |
|---|---|---|
| C1 start or wait | 4986 | 0 |
| C2 which caller | 3944 | 0 |
| C3 which server | 3944 | 0 |
| timing | 7872 (steps) | 0 |
| state bookkeeping | 7872 (steps) | 0 |

Steps with a mismatch: 0 of 7872. No errors were reported.

The 10-minute cutoff is inferred from the data. The recorded starts fall between 9.45 and 10.03 minutes, so any value in that range would also fit; 10 is the natural choice. The check passing does not prove the grace rule is the real mechanism, only that it reproduces every recorded decision here.