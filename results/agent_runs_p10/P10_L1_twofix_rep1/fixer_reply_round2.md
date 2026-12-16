Files read in this turn (since my last message): `CLAUDE.md`, `report.md`, `description.md`, `sim/simulator.py`, `log.md`, `check/report.md`, `check/mismatches.csv`, and, through scripts in `tmp/`, `data/events.csv` and `data/history.jsonl`.

## Result

`python check_logic.py` now reports zero mismatches on every component: C1 0 of 1523, C2 0 of 1245, C3 0 of 1245, timing 0 of 2518, state bookkeeping 0 of 2518. Before the changes, the validation report had C1 at 132 mismatches, C3 at 5 and bookkeeping at 1220.

## What was wrong

1. **Finished jobs went back into the queue.** `simulate_period` appended each job to the queue when its repair ended, so it was repaired again. This caused most of the bookkeeping mismatches. I removed that append, so a job leaves the shop when its repair ends.

2. **Technicians did not always start at once.** The description says a free technician always starts a job it can serve. The recorded events show otherwise: after a continuous work spell of 60 minutes or more, a technician waits 15 minutes after its repair ends before it takes the next job. Below 60 minutes it starts at once. Decisions with less than 15 minutes idle split cleanly at 60 minutes of contiguous busy time: starts all below 59.47 min, waits all above 60.29 min. The threshold is therefore 60 min, and the break is 15 min. This rule is inferred from the data, not taken from the description.

## Changes

- `sim/simulator.py`: the completion fix; a break rule (`REST_AFTER = 60`, `REST_LEN = 15`), with a break end treated as a dispatch event; the spell and break state at `t_start` worked out from `today`.
- `description.md`: rewrote "Working time" (now "Working time and breaks") and the first sentence of "Dispatch rule". Input models, headings and "Changes from the previous version" are untouched.
- `log.md`: written up for this round.
- `sim/fit.py` and `sim/params.json` are unchanged, and no surrogate was used.

## Choices to check

- A spell is contiguous busy time: any idle gap ends it, and a repair that starts the instant the previous one ends continues it. This was the definition that gave the clean split.
- The break starts at the end of the repair that ends the spell.
- I ran `check_logic.py` twice (the limit is 10). The validation team's own report has not been regenerated, so stage 1 has not been re-scored by them.
- Scratch analysis scripts are in `tmp/`.