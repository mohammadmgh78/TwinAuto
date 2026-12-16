The rebuild is done. I changed only the three lines the "Changes from the previous version" subsection concerns, and both required runs work.

**Changes**

1. **Queue (`sim/simulator.py`, depart branch):** the old code appended a finished job back into the queue. Now a `depart` only frees the technician and the job is never re-queued, so each job starts once and departs once.
2. **Arrival rate fit (`sim/fit.py`):** `lambda_p` is now the arrivals in period `p` summed over all days, divided by (number of distinct days × 30). Before, it divided by the per-period row count, which gives the same result on complete data but not the rule as written.
3. **Repair time fit (`sim/fit.py`):** `mu_k` and `sigma_k` are the maximum-likelihood estimates from `ln(s)` over the `service` values in `starts`. Starts with no `service` value are now skipped. The MLE code (mean of `ln(s)`, divisor-`n` standard deviation) was already in place.

I kept one guard the spec does not mention: starts with a non-positive service value are skipped, because `ln` is undefined for them. The simulator's logic, the other input models and the interface are unchanged.

**Runs**
- `python sim/fit.py data/` ran without error and saved `sim/params.json`. Fitted rates per period run from 0.091 to 0.287 jobs/min. Lognormal parameters: A (mu 2.012, sigma 0.468), B (mu 2.479, sigma 0.654), C (mu 1.644, sigma 0.480).
- `simulate_period` with `record=True` on the first recorded state in `history.jsonl` returned `y`, `events`, `state` and `inputs` in the required format. The test script is `tmp/rebuild_smoke.py`. I did not compare outputs with the recorded values.

**Files read since my last message**
- `CLAUDE.md` (from disk)
- `sim/fit.py`
- `sim/simulator.py`
- `sim/` directory listing
- `data/history.jsonl`: only its first line, read by the test script to get a recorded state

**Files written:** `sim/simulator.py`, `sim/fit.py`, `sim/params.json`, `tmp/rebuild_smoke.py`.

READY FOR REVIEW