Stage 1 now passes with zero mismatches: C1, C2, C3, timing and state bookkeeping are all at 0 out of their totals, with no errors. The checker ran three times of the ten allowed (the baseline, then after each fix).

**What was wrong and what I changed**

1. **Picker start rule (the main C1 fault).** The recorded pickers start only when the pack queue holds fewer than 4 orders **and** either the pick queue holds at least 3 orders or the head has waited at least 6 minutes. The description had only the pack-queue condition. I fitted this from the event log: it explains every one of the 5,208 recorded picker decisions, with no exceptions among the starts. The 6-minute trigger fires with no event (order 1 arrives at 3.06 and starts at 9.06), so `sim/simulator.py` now schedules a check at head arrival + 6 minutes. At a check the offer loop runs and no event is recorded.
2. **Missing pick-end events (the timing fault).** The simulator never emitted the `depart` event for a picker finishing an order, so all 1,565 timing mismatches were pick completions reported as "model []". I added `(t, "depart", id, server)` at the pick end. The spec's wording ("there is no separate event") is ambiguous here. I read it as "the pick end is the picker's depart event, and joining the pack queue needs no extra event", since that is how `events.csv` records it. If the validation team meant otherwise, this is the line to revisit.
3. **Pack-queue join time.** An order that finished picking was given `q` = its arrival time. All 77 pack-queue entries in `history.jsonl` have `q` equal to the pick-end time, so it now uses the pick-end time.

**Files changed**
- `sim/simulator.py`: the picker rule, the wait check, the pick-end event, and the pack-queue join time.
- `description.md`: only the picker bullet and the "rules are checked between events" bullet. The input models, headings and "Changes from the previous version" are untouched.
- `log.md`: appended the round summary and counts.
- `sim/fit.py`, `sim/params.json` and `surrogates/` are unchanged. The description names no surrogate.

**Files read since my previous message:** `check/report.md`, `check/mismatches.csv`, `log.md`, and my own scripts `tmp/analyze_picker.py` and `tmp/repro_timing.py`.

**Summary of the last check (3rd run):** C1 0/6772; C2 0/3143; C3 0/3143; timing 0/5464 steps; state bookkeeping 0/5464 steps; steps with a mismatch 0/5464; no simulator errors.