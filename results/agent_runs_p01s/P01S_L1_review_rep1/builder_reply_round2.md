I re-read `CLAUDE.md` from disk and compared it against the model. One rule changed, so I updated the model.

**Files read since my last message:** `CLAUDE.md` (from disk, re-read in full). I did not read any other file.

**Comparison against the current System description**
- Lines 34–79 (capacity 8, balking, service, processing order, window, outputs): unchanged. The implementation already matches.
- Line 50, Server 2 rule: **changed** from "at least **5** customers are waiting" to "at least **3** customers are waiting".
- Lines 83–87 (Poisson arrivals with per-period λ_p, lognormal service fitted by mean and ddof=0 SD of ln S, conditional remaining-service draw): unchanged.
- Lines 107–145 (interface): unchanged.

**What I changed**
- `sim/simulator.py`: `OVERFLOW_THRESHOLD` 5 → 3, and the module docstring now says 3.
- `sim/fit.py` and `sim/params.json`: not changed. The threshold does not enter the parameter fit, so the existing parameters remain valid.
- `tmp/debug_sim.py`: the debug check for the Server 2 start rule now uses 3. I also fixed an off-by-one in that check: the waiting count at the check includes the customer being started.

**Debug results with threshold 3:** the capacity and Server 2 start checks pass. The mid-period run and a simulated run for period 11 complete without error. As before, I did not compare outputs with the history.

READY FOR REVIEW — Server 2 overflow threshold changed from 5 to 3 to match the current System description; all other rules and input models unchanged.