Rebuild done. The only change was the service-time source in `sim/fit.py`. `simulator.py` did not need any change this round.

**Files read since my last message:** `CLAUDE.md` (from disk), `sim/fit.py`, `sim/simulator.py`. The `fit.py` run read `data/history.jsonl` and `data/events.csv`. The one-period test read the first line of `data/history.jsonl`.

**What changed**
- `sim/fit.py`: the triage and consultation durations are now taken from `events.csv`. For each `(day, id, server)`, the duration is the `depart` time minus the `start` time, with times as `30 × period + time`. Triage uses server 1, and consultation uses servers 2 and 3. A `start` with no `depart` is not used. The class counts and arrival counts are unchanged, and the class still comes from `history.jsonl`.
- The earlier bullets in "Changes from the previous version" (period factor `F`, `j`, arrival counts from `events.csv`, file layout) were already in the code. I did not touch them.

**Run results**
- `sim/params.json` was saved from `fit.py` on `data/`. Consultation log-mean is 2.188 and log-sd is 0.510. Triage log-mean is 1.053 and log-sd is 0.386. `k` = 47.27, `j` = 7.595, `p_urgent` = 0.284.
- One `simulate_period` call with `record=True` on the first recorded state of `data/history.jsonl` ran without error. It returned `y`, `events`, `state` and `inputs` in the required format. The output was `y = (0, 0, 0, 0)` with 16 events and 4 arrivals. I did not check that result, as CLAUDE.md asks.

The test script is at `tmp/run_once.py`.

READY FOR REVIEW — Rebuilt `sim/fit.py` so the triage and consultation durations come from `events.csv` (depart minus start, paired by day, id and server). Re-ran `fit.py` and saved `sim/params.json`. `sim/simulator.py` is unchanged this round.