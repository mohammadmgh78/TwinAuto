I re-read `CLAUDE.md` from disk and compared it with the model. One rule changed, and I updated the model to match.

**What changed**
- Server 2 overflow threshold: from "at least 5 customers waiting" to "at least 3". This is the rule at line 45 (start rule) and line 51 (step 3, start checks).
- `sim/simulator.py`: `OVERFLOW_THRESHOLD` changed from 5 to 3. The check at line 208 uses this constant.
- `tmp/test_sim.py`: the replay check that asserts the Server 2 threshold now expects at least 3. It was hard-coded to 5 and would otherwise have failed.

**Nothing else differed.** I compared every other line: capacity 8, balking, Server 1 start rule, processing order, initial-state rules, ids, arrival and service inputs, the conditional remaining-service draw, outputs, and the interface. All still match. The threshold is not a fitted parameter, so `sim/params.json` is unchanged and I did not refit.

**Debug checks after the change**
- Fixed-input full periods: 200 trials passed.
- Random initial states with simulated arrivals: 200 trials passed.
- Split at t=15 matches the full run: 100 of 100 trials.

I did not validate outputs or compare against `events.csv`.

**Files read since my previous message:** `CLAUDE.md` (from disk, via Read). `sim/simulator.py` and `sim/params.json` were accessed by the grep and by the test run; I did not open them with the Read tool. `tmp/test_sim.py` was edited and run; the test loads `sim/params.json`.

READY FOR REVIEW

Summary: Rebuilt for the collector's change. Server 2 now starts only when at least 3 customers are waiting (previously 5). No other changes. Debug checks pass.