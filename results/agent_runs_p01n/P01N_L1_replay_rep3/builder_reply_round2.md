The collector changed one rule, so I changed the model to match. Everything else matches the current `CLAUDE.md`.

**Files read in this message:** `builder/CLAUDE.md` (from disk), `builder/sim/simulator.py` (grep of the threshold lines), and the debug tests in `builder/tmp/test_sim.py` (run and edited).

## What changed

- **Server 2 overflow threshold: 5 → 3.** The System description (line 45) now reads "at least 3 customers are waiting in the queue at that moment". `S2_QUEUE_MIN = 3` in `sim/simulator.py:19`. The comparison at `sim/simulator.py:146` uses the constant, so it did not need a change.
- **Added debug test** (`tmp/test_sim.py`, case 3b): with 2 waiting, Server 2 stays idle; with 3 waiting, it starts the head customer. The test passes.
- **Unchanged:** `sim/fit.py` and `sim/params.json`. The threshold is a logic rule and does not enter the fit.

## Rule-by-rule comparison

The rules I compared against the current file (with the new threshold):
- Line 39 (capacity 8, count after departures at the same instant): matches.
- Line 43 (S1 start rule): matches.
- Line 45 (S2 start rule): changed to 3 as above.
- Line 47 and line 49 (checks after every event; departure-before-arrival order): match.
- Lines 51 and 53 (window and starting state, no start rule at `t_start`): match.
- Line 55 and lines 57–62 (ids and events recorded): match.
- Lines 65–69 (outputs and returned state): match.
- Lines 73–79 (input models 1–4): match. The `params.json` values are unchanged.
- Lines 121–135 (interface): match.

One point to check in the validation: the description says the S2 count includes a just-joined customer and is taken before the started customer is removed. My code runs the S1 start rule first (as the "checks after every event" rule requires), so the count Server 2 sees is the queue after any Server 1 start at that instant. I read that as intended. If the collector meant the count before any start at that instant, the change is one line.

READY FOR REVIEW — Summary: Server 2 overflow threshold changed from 5 to 3 in `sim/simulator.py`, with a debug test for the new threshold added to `tmp/test_sim.py`. All debug tests pass. No other differences from the System description.