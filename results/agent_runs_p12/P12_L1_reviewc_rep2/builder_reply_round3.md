The packing-time change is in, and the model runs and returns the required format. I did not compare outputs with the recorded history, as instructed.

**Files read since the start of this round:** `CLAUDE.md` (from disk), `sim/fit.py`, `sim/simulator.py`. The run scripts also read `data/history.jsonl`: `sim/fit.py` reads all of it, and `tmp/check_run.py` reads its first line.

**What changed (only the packing-time lines, per "Changes from the previous version"):**

- `sim/fit.py`
  - Replaced the exponential rate `pack_rate` with `pack_mu` and `pack_sigma`: the mean and standard deviation (ddof = 0) of the log pack times, pooled over all recorded pack times.
  - Updated the module docstring line for packing.
- `sim/simulator.py`
  - Loads `pack_mu` and `pack_sigma` in place of `pack_rate`.
  - A new packing (`_next_service` for server 3) is a lognormal draw.
  - A packing in progress at `t_start` with `total` = `None` uses the same conditioned lognormal draw as picking (`_lognormal_total(elapsed, ...)`). When `total` is given, the remaining time is `total − elapsed`, as before.
  - Picking, the offer loop, the release rule, the outputs and the recording are unchanged.

**Runs:**

- `python sim/fit.py` on `data/` wrote `sim/params.json`. The pack parameters are `pack_mu` = 0.84877 and `pack_sigma` = 0.37596. The arrival rates, size distribution and pick parameters are the same values as before.
- `tmp/check_run.py` ran `simulate_period` once on the first recorded state, with `record=True`, using a seeded generator. It returned `y`, `events` (23 entries), `state` (keys `next_id`, `queue`, `pack_queue`, `servers`) and `inputs` (keys `arrivals`, `service`, with service lists for servers 1, 2 and 3), so the required format is met. The `y` values were printed only to confirm the format; I did not compare them with the recorded outputs.

READY FOR REVIEW