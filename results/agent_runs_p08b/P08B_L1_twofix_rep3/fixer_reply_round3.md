Stage 1 now passes on the step replay: 0 mismatches in 9,972 steps, with C2 at 0 of 4,858 (it was 392 before). I did not use the surrogate.

**The C2 fault.** The recorded events show that a Standard caller's patience is 2 minutes, not 5, if a Standard caller balked less than 10 minutes earlier. Otherwise it stays at 5 minutes. Every one of the 392 mismatches was a Standard start in the 2–5 minute band, and the rule above fits all 1,367 decisions with both classes waiting. The cut-offs are sharp in the data: 2 minutes (between 1.995 and 2.007), 5 minutes (between 4.978 and 5.004), and the 10-minute balk window (between 9.966 and 10.039). Premium balks don't affect it. The round-1 note in `log.md` said no feature explained this band; that was wrong, and I've corrected it there.

**Changes**
- `sim/simulator.py`: the last Standard balk is read from `state['today']['abandonments']` and updated at each balk in the window. Rule 1 in dispatch uses patience 2 minutes if that balk was less than 10 minutes before the current instant, else 5 minutes.
- `description.md`: rule 1 of *Dispatch* now states the 5/2-minute patience and the 10-minute balk window. Nothing else changed.
- `log.md`: appended a round-2 entry with the cause, the changes and the final counts.
- No changes to `sim/fit.py`, `sim/params.json` or the input models.

**Files read since my last message:** `report.md`, `description.md`, `sim/simulator.py`, `check_logic.py`, `check/report.md`, `check/mismatches.csv`, `data/events.csv` (head), `data/history.jsonl` (head), `surrogates/surrogate.py`, `surrogates/surrogate.json`, `log.md`, and my scratch scripts in `tmp/`.

**Last check (`python check_logic.py`):** Steps 9972; steps with a mismatch 0. C1 0/4858, C2 0/4858, C3 0/4858, timing 0/9972, state bookkeeping 0/9972, no errors. I ran the check twice (once for the baseline, once after the fix).