The rebuild is done: the wait measurement now uses the caller's arrival time, and nothing else changed.

**Files read:**
- `CLAUDE.md` (from disk)
- `sim/fit.py`
- `sim/simulator.py`
- `data/history.jsonl` (read by `sim/fit.py` during the refit, and by `tmp/run_once.py` for the single test state)

**Changes**
- `sim/simulator.py`, `_Run.start()`:
  - The wait is now `t - c['arr']`, the caller's arrival time, instead of the queue-joining time `q`.
  - I removed the loop that reset `q = t` for every waiting caller when any caller started service. The queue-joining time is now fixed at arrival and never changed.
- `sim/fit.py`: unchanged. The change list does not concern fitting. The arrival-rate and lognormal estimates are the same as before.

**Refit:** I ran `sim/fit.py` on `data/` and saved `sim/params.json`. The results are λ = 0.5479 calls/min (3945 arrivals over 7200 minutes) and lognormal μ = 1.0580, σ = 0.5273 (3944 service requirements, none zero).

**Test run:** I called `simulate_period` once on the state of the first history line (day 1, period 0), with `fixed` set to None and `record=True`, using a fixed seed. It returned `y`, `events`, `state` and `inputs` in the required format. I did not compare the outputs or events with the recorded ones.

The test script is in `tmp/run_once.py`.

READY FOR REVIEW