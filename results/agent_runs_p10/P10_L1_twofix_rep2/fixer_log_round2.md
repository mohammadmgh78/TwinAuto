# Logic fixer log

## Round 1 correction

**What was wrong**

1. `sim/simulator.py`: when a repair ended, the finished job was appended back onto the queue, so it was waiting again. This caused the state bookkeeping mismatches (1220 steps) and the false starts that followed from them. Fixed: the job leaves the shop at its completion.
2. `sim/simulator.py`: the description's "no breaks" rule does not match the recorded events. After a long work spell (60 minutes or more, from the spell's first start to the completion that ends it), a technician started no repair during the 15 minutes after that completion (the C1 table in the report: 0 starts out of 207 decisions for spells of 60–70 minutes at 0–15 minutes since the last completion; all 24 decisions at 15–16 minutes started). The model did not have this rule, which caused the C1 mismatches (132 in the first replay) and the C3 mismatches (5 in the first replay, 49 after fix 1).

**What was changed**

- `sim/simulator.py`:
  - Job leaves the shop at its completion (no re-queueing).
  - Work-spell bookkeeping: a spell is a run of repairs with no idle time between them; it is rebuilt from `state['today']` at the start of each period and updated during the window. A completion ends a spell; if the spell length (first start to completion) is at least `LONG_SPELL` = 60 minutes, the technician is on break until completion + `BREAK` = 15 minutes. During the break the technician is not offered work (not in `dispatch`), and a check is made at the end of the break so that it can start a waiting job then.
- `description.md`: rewrote the "Working time" rule to state the break rule and the spell definition. No other part of the description was changed.

**Limits**

- The break duration (15 minutes) and the spell threshold (60 minutes) are read off the report's tables: spells of 50–60 minutes start normally, and spells of 60–70 minutes are blocked. The exact threshold between 50 and 60 minutes is not pinned down by the data; 60 was used. The 15-minute break reproduces all 15-minute-and-later decisions.
- No surrogate was provided this round; the break rule is an inferred rule, not a surrogate.

**Counts of the last check** (last of 4 runs of `python check_logic.py` in this round)

| Component | Checked | Mismatches |
|---|---|---|
| C1 start or wait | 1523 | 0 |
| C2 which job | 1245 | 0 |
| C3 which server | 1245 | 0 |
| timing | 2518 (steps) | 0 |
| state bookkeeping | 2518 (steps) | 0 |

Steps with a mismatch: 0 of 2518.

**Summary:** Fixed the job re-queued at completion (bookkeeping), and added a 15-minute break after a completed spell of 60+ minutes (C1, C3). The last replay has no mismatch in any part. Changed `sim/simulator.py` and `description.md` (Working time rule only).
