Rebuild is done. I changed one line in `sim/fit.py` and left `sim/simulator.py` unchanged.

**What changed**
- `sim/fit.py`, the per-class entry in `fit()`: now returns `n` (the number of repairs used), `mu` and `sigma` for each class A, B, C and B3. The `n` value is `len(logs[c])`. Nothing else in the file was touched.

**What I checked and left alone**
- Service classes (item 3 and the Repair time logic): `fit.py` already uses `_service_class`, so class B is type-B repairs by Technician 2 and class B3 is type-B repairs by Technician 3.
- Job in repair at `t_start` (item 4): `simulator.py` already uses `_svc_class(k, i+1)` to pick the class for the conditional draw.
- Job type (clarification) and the two other items concern only the text of the description, so no code change was needed.

**Run results**
- `python sim/fit.py data` ran and wrote `sim/params.json`. Counts: A n=484, B n=322, C n=268, B3 n=171.
- One `simulate_period` call on `rows[0]` of `data/history.jsonl` (period 0, `fixed` = None for both arrivals and service, `rng` seeded with 1, `record=True`). It returned `y = (0.0, 0.25, 0.0, 0.0)`. It returned 10 events, and `state` has keys `next_id`, `queue`, `servers`. `inputs` has keys `arrivals`, `service`. The check script is `tmp/check_sim.py`.
- I did not compare any outputs or events with the recorded values.

Files read since my last message: `CLAUDE.md`, `sim/fit.py`, `sim/simulator.py`, `data/history.jsonl` (read only by the one-off check script, as the required single run), and `sim/params.json` (written, not read).

READY FOR REVIEW