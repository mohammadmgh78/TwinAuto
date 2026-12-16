The rebuild is done. I changed only the Agent 3 parts of `sim/simulator.py`. `sim/fit.py` is unchanged, because the changes concern only the logic, and the input models are marked "no change".

**Files read since my last message:**
- `CLAUDE.md` (read from disk)
- `sim/simulator.py`
- `sim/fit.py`
- `data/history.jsonl` (first line only, to get a recorded state for the smoke test)

**What changed in `sim/simulator.py`**
- **Agent 3 state tracking:** `_Run.__init__` now sets `self.s3_last` from `state['today']['servers'][2]['last_completion']` (or `None`). Each Agent 3 completion in the window updates it.
- **On-phones test:** a new method `on_phones3(t)` returns true if Agent 3 is busy, or if it is free and `t < s3_last + 10` (with the 1e-6 tolerance). This covers the "10 minutes after a call ends with nobody waiting" rule and the `t_start` rule, since both read the same value.
- **Dispatch rule 3:** Agent 3 now starts when it is free and the queue is non-empty, and either the queue has 4 or more callers or `on_phones3(t)` is true.
- **Depart on server 3:** it records `s3_last = t`. If the queue is non-empty, Agent 3 starts the head caller at once. If the queue is empty, it becomes free and stays on the phones until `t + 10`, with no extra code needed. Dispatch then runs as before.

**Unchanged:** the arrival and service input models, the event ordering, the outputs, and the interface.

**Run checks (as the rules require)**
- `python sim/fit.py data` ran and saved `sim/params.json`: λ = 0.54792 calls/min, lognormal μ = 1.05795 and σ = 0.52732.
- One `simulate_period` call on the first recorded state (`record=True`, seed 1) ran without error. It returned `y = (1.042, 0.0667, 0.2667, 0.9375)` and 45 events. The result has `events`, `state` (keys `next_id`, `queue`, `servers`) and `inputs` (18 arrivals; service lists of 8, 6 and 1). I did not compare these with the recorded outputs.

READY FOR REVIEW