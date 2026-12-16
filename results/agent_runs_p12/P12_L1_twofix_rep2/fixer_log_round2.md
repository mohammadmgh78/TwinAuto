# Logic fixer log

## Round 1 (report.md: stage 1 did not pass, C1 74.0%, timing 71.4%)

**What was wrong**

1. **Picker start rule (C1, 1764 mismatches).** The code and the description start a picker as soon as it is free and the pack queue holds fewer than 4 orders. The recorded events do not do this. Picks start either when the pick queue holds at least 3 orders, or when the head order of the pick queue has waited 6 minutes since its arrival (e.g. order 1 arrives at 3.060 and starts at 9.060, order 3 arrives at 12.006 and starts at 18.006 with a free picker from 15.022). Scratch test (`tmp/analyze.py`) over all 1579 recorded picker starts: queue threshold 3 and wait threshold 6.0 with pack limit 4 is the only combination with zero violations.
2. **Picker completion not recorded (timing, 1565 mismatches).** `events.csv` records a `depart` with the picker's server when picking ends. The simulator recorded no event at that moment.
3. **Pack-queue join time.** When picking ends, the order joined the pack queue with `q` = its arrival time instead of the picking-end time. The recorded packer waits confirm the picking-end time (e.g. order 2: packer start 18.153 − pick end 15.796 = 2.357, and the recorded `wait` is 2.3567). The replay did not show this directly: bookkeeping was only checked in steps where every decision matched, and none did before the other fixes.

**What I changed**

- `sim/simulator.py`:
  - New constants `PICK_QUEUE_MIN = 3`, `PICK_WAIT_MIN = 6.0`.
  - Picker start test (`_may_pick`): pack queue < 4 and (pick queue ≥ 3 or head wait ≥ 6). Used in the offer loop.
  - Timed check (`check_time`): a free picker is re-offered at head arrival + 6 minutes. A check is not an event and is not recorded.
  - Picker completion now appends `(t, "depart", id, server)` to the events.
  - Pack-queue entry uses `q = t` (the picking-end time).
- `description.md`: the picker start rule now states the queue-3 / wait-6 condition; the "rules are checked" bullet adds the 6-minute check; the event list says a picker finishing is recorded as a depart of its server. Input models and "Changes from the previous version" unchanged.
- `sim/fit.py`, `sim/params.json`: unchanged.

**Last check** (`python check_logic.py`, run 1 of 10)

| Component | Checked | Mismatches |
|---|---|---|
| C1 start or wait | 6772 | 0 |
| C2 which order | 3143 | 0 |
| C3 which server | 3143 | 0 |
| timing | 5464 (steps) | 0 |
| state bookkeeping | 5464 (steps) | 0 |

Steps with a mismatch: 0 of 5464. No surrogate was named, so none was applied. Smoke test: 16 periods with simulated inputs and a fixed-input run both run without error.
