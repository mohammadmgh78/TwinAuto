Stage 1 now passes with zero mismatches, so the logic is corrected and the model reproduces every recorded picker decision, timing and bookkeeping step.

**Files read since your message:** `CLAUDE.md` (provided), `report.md`, `description.md`, `sim/simulator.py`, `log.md`, `check_logic.py`, `sim/fit.py`, `sim/params.json`, `data/history.jsonl` and `data/events.csv` (the head of each by hand, and in full through my tmp scripts), `check/report.md`, `check/mismatches.csv`. I wrote scripts in `tmp/` (`analyze.py`, `analyze2.py`, `picker_decisions.csv`).

**What was wrong and what I changed**

1. **Picker start rule (C1, 1764 mismatches).** The description says a free picker starts at once, as long as the pack queue holds fewer than 4 orders. The recorded events show a further condition: a picker starts only when the pick queue holds at least 3 orders, or the head order has waited 6 minutes since arrival. About 750 picks start at exactly 6.0 minutes of wait. The pack-queue limit of 4 is confirmed. On all 5,208 recorded picker decisions, the rule with pack < 4 predicts every one. I changed `sim/simulator.py` to apply this rule. The description disagreed with the recorded events, so I followed the events.
2. **Missing picker completion events (timing, 1565 mismatches).** When a picker finished, the simulator did not record a `depart` event, though the description lists it as an event and the real log has it. I now record it with the picker's server.
3. **Pack-queue join time.** An order's `q` in the pack queue was set to its arrival time. It is now the time its picking ends.
4. **New check instant.** The 6-minute release is not triggered by an arrival or completion, so the simulator schedules a non-recorded check at head arrival + 6 minutes while a picker is free and waiting for it.

`description.md`: I changed only the picker bullet under "Which server starts which order" and the "rules are checked" bullet. The input models, outputs and "Changes from the previous version" are untouched. `log.md` has the entry for this round.

**Last check** (`python check_logic.py`, run 2 of at most 10 in this round; the first run, after the picker change alone, left only the timing mismatches):
- Steps: 5464; steps with a mismatch: 0.
- C1 start or wait: 6772 checked, 0 mismatches. C2: 3143, 0. C3: 3143, 0. Timing: 5464 steps, 0. State bookkeeping: 5464 steps, 0. No errors.
- Stage 1 passes at 100% against the 95% threshold. The report has no stage-2 note, and there is no surrogate.

**Choices I made:** the 3-order and 6-minute values are fitted constants from the data, and I did not change `fit.py` or `params.json`. I did not re-run the checker against different data, so I cannot say whether these thresholds hold beyond days 1–15.