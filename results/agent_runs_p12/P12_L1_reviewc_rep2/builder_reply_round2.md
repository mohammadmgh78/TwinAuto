The rebuild is done. I changed only `sim/simulator.py`; `sim/fit.py` is unchanged because none of the three listed changes touch fitting.

**Changes in `sim/simulator.py`**
1. **Picker release rule:** a free picker now starts only if the pick-queue head is released: the queue holds 3 or more orders, or the head has waited at least 6 minutes (with the 1e-6 tolerance). This is in a new `_released(t)` check inside the offer loop, next to the existing pack-queue condition (fewer than 4).
2. **Release check instant:** the event loop has a new candidate for the instant the current head reaches `arr + 6`. When it is the earliest candidate, it runs the offer loop and is not recorded or counted as an event. A `checked_head` marker ensures each head gets one check, so the loop cannot stall. Candidates before `t_start` are clamped to `t_start`, and instants at or after `t_stop` are ignored.
3. **Picker finish record:** when picker 1 or 2 finishes, a `(t, 'depart', id, server)` event is recorded at that instant.

**Run results**
- `python sim/fit.py data` ran and wrote `sim/params.json`.
- A single-state run on the first line of `data/history.jsonl` with `record=True` returned `y`, `events`, `state` and `inputs` in the required format. The `y` values were not compared against the history.

**Observation, not changed:** pack-queue entries are created with `"q": order["arr"]`, so `q` holds the arrival time, not the time the picking ended. The System description says `q` is the time the order joined this queue. This line is not in the listed changes, so I left it alone. It affects only the `q` field in recorded state, and it should be fixed in the next round if the collector confirms it.

**Files read since my previous message:** `CLAUDE.md`, `sim/fit.py`, `sim/simulator.py`. The test and fit runs also read `data/history.jsonl` (the fit reads all of it, the test reads only its first line).

READY FOR REVIEW
Summary: picker start now requires a released pick-queue head (≥3 orders, or head waited ≥6 min); the offer loop also runs at each head's 6-minute release instant (unrecorded); picker finishes record a `depart` event with the picker's server number. `fit.py` is unchanged and `params.json` was regenerated.