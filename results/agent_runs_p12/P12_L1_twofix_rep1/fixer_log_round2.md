# Logic fixer log

## Round 1 (check of the model as received: stage 1 failed)

**What was wrong**
1. Picker start rule (C1, about 1764 mismatches). The description has a pickers-start-at-once rule. The recorded events show a picker starts its head order only when the pick queue holds at least 3 orders, or the head order has waited 6 minutes since arrival (about 750 picks start at exactly 6.0 minutes of wait). The pack-queue limit (fewer than 4) is confirmed: no picker started with 4 or more orders in the pack queue. Checked on all 5,208 picker decisions in the event log (tmp/analyze2.py): with pack < 4, the new rule predicts every decision.
2. Picker completions were not recorded as events (timing, about 1565 mismatches). The description lists "a picker finishes picking" as an event, and the recorded log has it as `depart` with server 1 or 2. The model did not output it.
3. Bookkeeping: an order's pack-queue join time `q` was set to its arrival time, not to the moment its picking ended.

**What changed**
- `sim/simulator.py`:
  - New constants `PICK_QUEUE_RELEASE = 3` and `PICK_WAIT_RELEASE = 6.0`, and a method `_picking_released(t)`. `offer()` now starts a picker only if the pack queue holds fewer than 4 orders and `_picking_released(t)` holds.
  - `offer()` schedules `next_check` = arrival of the head order + 6 when a picker is free, the pick queue holds fewer than 3 orders and the pack queue holds fewer than 4. The main loop treats `next_check` as a candidate, with kind `check` (priority after arrivals). A check runs the offer loop and records nothing.
  - On picking end: a `depart` event is recorded with the picker's server, and the order joins the pack queue with `q = t`.
- `description.md`: the picker bullet now states the 3-order / 6-minute condition; the "rules are checked" rule now includes the 6-minute instant. Nothing else changed.
- Inputs (`sim/fit.py`, `sim/params.json`) unchanged.

**Last check** (`python check_logic.py`, run 2 of at most 10 in this round)
- Steps: 5464; steps with a mismatch: 0.
- C1 start or wait: 6772 checked, 0 mismatches. C2: 3143, 0. C3: 3143, 0. Timing: 5464 steps, 0. State bookkeeping: 5464 steps, 0. No errors.
- Stage 1 passes at 100% against the 95% threshold; the report has no stage-2 note.

Summary: picker start rule corrected (3 waiting or 6-minute head wait, pack < 4); picker completions recorded as `depart` events; pack-queue join time fixed. Last check: 0 mismatches in all parts.
