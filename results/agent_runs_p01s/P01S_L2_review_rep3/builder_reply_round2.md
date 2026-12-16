I re-read CLAUDE.md from disk and rebuilt the model. Two rules had changed, and I've updated the simulator to match.

**Files read in this message:** `builder/CLAUDE.md` (from disk). The scripts `sim/fit.py`, `tmp/debug_checks.py` and `tmp/input_checks.py` ran and read `data/history.jsonl`, and I edited `sim/simulator.py` and `tmp/debug_checks.py`. I did not open `data/events.csv`.

**What changed (from comparing the disk copy rule by rule):**
1. Line 47: Server 2 threshold is now "at least 3 customers are waiting" (was 5). The simulator constant `OVERFLOW_THRESHOLD` is now 3.
2. Line 47: Server 2 now takes "the waiting customer at the front of the queue, the one that has waited longest" (was the back). In `sim/simulator.py`, both the Server 2 completion check and the arrival check now use `queue.pop(0)`.

**What matched, unchanged:** lines 41 and 45 (capacity 8, balking, Server 1 front of queue); lines 50–51 (processing order); lines 54–56 (outputs); lines 60, 62 and 64 (Poisson arrivals, lognormal service, conditioned remaining service); lines 104–118 (interface). The fit does not use the threshold or queue side, so `sim/params.json` is the same as before: I re-ran `fit.py` and it reproduced the same values.

**Checks (debugging only):**
- `tmp/debug_checks.py` passes. The replay check now uses threshold 3. In the burst case, Server 2 takes customer 1 (the front), and y2 = 29/30 as hand-calculated.
- `tmp/input_checks.py` is unchanged: service KS p = 0.27 against the fitted lognormal.

No validation was run against the history or `events.csv`.

READY FOR REVIEW: `sim/fit.py`, `sim/simulator.py`, `sim/params.json`. Changed: Server 2 threshold 5 → 3 and Server 2 takes from the front of the queue.