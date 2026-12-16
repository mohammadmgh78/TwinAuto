Stage 1 now passes on the step replay: every part has 0 mismatches, including C1 (1523 decisions), C2, C3, timing and state bookkeeping (2518 steps each).

**Files read in this turn:** `CLAUDE.md`, `report.md`, `description.md`, `sim/simulator.py`, `check/report.md`, `check/mismatches.csv`, `log.md`. Also ran `check_logic.py` four times.

**What was wrong and what I changed**

1. **Bookkeeping (1220 mismatches):** when a repair ended, `simulator.py` put the finished job back in the queue. Removing that re-queue fixed bookkeeping and most of the false starts.
2. **C1 and C3 (132 and 5 at first, plus 49 after fix 1):** the recorded events show a rule the description does not have. A technician that completes a long work spell (60+ minutes from the spell's first start) starts nothing for 15 minutes after that completion. The report's tables show this: for spells of 60–70 minutes, 0 of 207 decisions started within 15 minutes of completion, and all 24 decisions at 15–16 minutes did start. I added this to the simulator, with the spell rebuilt from `state['today']` and a check at the end of each break so a waiting job can start then. A spell is a run of repairs with no idle time in between.

**Edits**
- `sim/simulator.py`: the two fixes above. I did not touch `fit.py`, `params.json` or any input model.
- `description.md`: only the "Working time" rule was rewritten to state the break and the spell definition. Headings and "Changes from the previous version" are unchanged.
- `log.md`: appended the round-1 entry with the causes, changes, and counts.

**Things you should know**
- The break rule is inferred from the recorded data, not a surrogate (the report says none was provided this round). It contradicts the description's "no breaks", so the builder and collector should see the rewritten rule.
- The 60-minute threshold is only bounded by the report's bins: spells of 50–60 minutes start normally and 60–70 are blocked. I used 60. The exact value between 50 and 60 is not settled by the data. The 15-minute break reproduces every decision at 15 minutes or later.