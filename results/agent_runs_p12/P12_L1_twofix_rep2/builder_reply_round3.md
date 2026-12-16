The rebuild is done. The only change in the System description is the packing-time model (server 3), so I changed only the pack-time parts of `sim/fit.py` and `sim/simulator.py`.

**Changes**

- **`sim/fit.py`:** the pack time is now lognormal. It fits `pack_mu` and `pack_sigma` as the mean and standard deviation (ddof=0, the same maximum-likelihood convention as picking) of the log of all recorded pack times. It replaces the old `pack_rate`. The docstring line for packing is updated to match.
- **`sim/simulator.py`:**
  - The `nu` parameter is replaced by `pack_mu` and `pack_sigma`.
  - The packer's service draw (a new order starting) is now a lognormal draw.
  - For an order already being packed with `total` = `None`, the full time is drawn from the lognormal conditioned on exceeding `elapsed`, using the same rule as picking. The remaining time is `total − elapsed`.
  - Where `total` is given, the remaining time is `total − elapsed`, as before.
- Nothing else changed. Arrivals, sizes, picking, the offer loop, the outputs and the recording are untouched.

**Runs**

- `python sim/fit.py data` ran and wrote `sim/params.json`. The new fit is `pack_mu` = 0.84877 and `pack_sigma` = 0.37596. The other parameters are unchanged from the previous fit.
- I ran `simulate_period` once on the first recorded state (period 0, day 1 in `data/history.jsonl`) with `record=True`, using a test script in `tmp/run_once.py`. It returned `y`, `events` (23 entries), `state` (keys `next_id`, `queue`, `pack_queue`, `servers`) and `inputs` (keys `arrivals`, `service`), all in the required format. I did not compare these outputs with the recorded ones.

**Files read since my last message**

- `CLAUDE.md` (from disk, under the builder folder)
- `sim/fit.py`
- `sim/simulator.py`
- `sim/params.json`
- `data/history.jsonl` (one line, read by the test script; `fit.py` also read the data folder)
- Listing of `sim/` (glob)

READY FOR REVIEW