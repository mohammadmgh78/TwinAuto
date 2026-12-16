# Logic fixer log

## Round 1 (report.md: stage 1 failed; C1 74.0%, timing 71.4%)

**What was wrong (found from the recorded events, tmp/analyze_picker.py):**
1. Picker start rule. The recorded pickers start only if the pack queue holds fewer than 4 orders (as described) AND (the pick queue holds at least 3 orders OR the head of the pick queue has waited at least 6 minutes). The description had only the pack-queue condition. Over the 5208 recorded picker decisions, this rule explains every start, and every refusal except those with pack queue 4 or 5. The 6-minute trigger fires with no event (e.g. order 1 arrives at 3.06 and starts at 9.06, wait 6.0).
2. Missing pick-end events. The simulator did not record the `depart` event (server 1 or 2) when picking ends, so every recorded pick completion showed as a timing mismatch ("completions at this instant: real [x], model []").
3. Pack-queue join time. An order that finished picking was put in the pack queue with `q` = its arrival time instead of the pick-end time (all 77 pack-queue entries in data/history.jsonl have q = pick-end time).

**What was changed:**
- `sim/simulator.py`:
  - constants `PICK_MIN_QUEUE = 3` and `PICK_MAX_WAIT = 6.0`;
  - `_picker_may_start(t)` implements the picker rule (pack-queue gate kept at 4);
  - `next_wait_check(t)`: when a picker is free and the pick queue holds fewer than 3 orders with pack queue below 4, a check is scheduled at head arrival + 6; at a check the offer loop runs, with no event recorded;
  - a pick end appends `(t, "depart", id, s)` to the events;
  - the order joins the pack queue with `q = t` (the pick-end time).
- `description.md`: the picker bullet of "Which server starts which order" now states the 3-order / 6-minute condition; the "rules are not checked between events" bullet now says the rules are also checked at the instant the 6-minute wait is reached. Nothing else changed (input models, headings and "Changes from the previous version" untouched).
- `sim/fit.py`, `sim/params.json` and `surrogates/`: not changed. No surrogate is named by the description.

**Counts of the last check (check_logic.py, 3rd run):**
- C1 start or wait: 0 of 6772 mismatches
- C2 which order: 0 of 3143
- C3 which server: 0 of 3143
- timing: 0 of 5464 steps
- state bookkeeping: 0 of 5464 steps
- steps with a mismatch: 0 of 5464; no simulator errors reported.
Checker runs used: 3 of 10 (baseline, after the picker-rule fix, after the pick-end event fix).
