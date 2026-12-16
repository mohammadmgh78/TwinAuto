Stage 1 now passes: the step replay shows zero mismatches in every part, after one run of `check_logic.py`. I corrected three things in `sim/simulator.py` and updated `description.md` to match.

**Files read this turn:** `CLAUDE.md` (given), `report.md`, `description.md`, `sim/simulator.py`, `check_logic.py`, `data/events.csv` (first 60 lines), `log.md`, `data/history.jsonl` (first 3 lines), `check/report.md`. I also wrote `tmp/analyze.py` and `tmp/smoke.py` for scratch testing.

**What was wrong and what I changed**

1. **Picker start rule (the main C1 and timing mismatches).** The code and the description start a free picker whenever the pack queue holds fewer than 4 orders. The recorded events do not follow that. Picks start when the pick queue holds at least 3 orders, or when the head order has waited 6 minutes since arrival. I tested the candidate rules against all 1579 recorded picker starts in `tmp/analyze.py`. Queue threshold 3, wait threshold 6.0 and pack limit 4 is the only combination with zero violations. Changing any one of them produces violations.
   - Code: `_may_pick`, `check_time` and a timed re-offer at the head order's arrival + 6 minutes. That check is not recorded as an event.
   - Description: the picker bullet and the "rules are checked" bullet now state this rule.
2. **Picker completion not recorded (timing).** `events.csv` has a `depart` with the picker's server when picking ends. The simulator recorded nothing at that moment. It now does. The CLAUDE.md wording says there is "no separate event" when an order joins the pack queue. I read the picker's depart as the recorded picking-end event that the data uses, not as a separate event, and noted that in the description.
3. **Pack-queue join time.** An order entering the pack queue took its arrival time as `q` instead of the picking-end time. The recorded packer waits confirm the picking-end time: order 2's packer wait is 18.153 − 15.796 = 2.357. The replay did not show this fault directly, because bookkeeping was only checked in steps where every decision matched, and none did before the other fixes. I made the change on the strength of the recorded waits.

**Last check** (run 1 of 10)

| Component | Checked | Mismatches |
|---|---|---|
| C1 start or wait | 6772 | 0 |
| C2 which order | 3143 | 0 |
| C3 which server | 3143 | 0 |
| timing | 5464 (steps) | 0 |
| state bookkeeping | 5464 (steps) | 0 |

Steps with a mismatch: 0 of 5464. No surrogate was named, so none was applied. The report has no stage-2 note. A smoke test ran 16 periods with simulated inputs and a fixed-input run without error. `sim/fit.py` and `sim/params.json` are unchanged. `log.md` has the full entry.