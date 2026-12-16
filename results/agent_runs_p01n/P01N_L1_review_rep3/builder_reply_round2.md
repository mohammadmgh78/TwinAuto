I re-read `CLAUDE.md` from disk and compared it with the model. One rule changed: the Server 2 overflow threshold went from 5 to 3. I updated the model to match.

**Files read since my last message:** `CLAUDE.md` (from disk). I also edited `sim/simulator.py` and `tmp/smoke.py`, and ran `tmp/smoke.py`, which imports `sim/simulator.py`. I did not open `data/` this round.

**What changed:**
- `sim/simulator.py` line 15: `OVERFLOW_QUEUE_MIN` from 5 to 3. The constant is used in one place, the Server 2 dispatch check. The initial-state dispatch uses the same function, so both rules now use 3.
- `tmp/smoke.py`: updated one check's label and comment to say 3 instead of 5. The expected results still hold, because the final queue is still 6 and Server 2 still starts at t = 0.

**What I compared and found unchanged:**
- Logic, capacity and balking: "The system holds at most 8 customers…" and "if the system already holds 8 customers, the customer balks…" match.
- Dispatch order and tie rules: "departures are processed before arrivals" and "Server 1's departure is processed before Server 2's" match.
- Outputs over the window: the `y1`, `y2` and `n_balk` definitions match.
- Input models: the arrival rates, lognormal service, and conditional draw for customers in service all match. `sim/fit.py` and `sim/params.json` need no change, because the threshold does not enter the fit.
- Interface: the `fit` and `simulate_period` signatures and the `events` and `state` formats match.

**Checks after the change:** the two hand cases, 300 random-input invariant trials, and 200 split-and-resume trials all pass, with the output shown above. The one-period default run also completes. These are debugging checks on made-up inputs only, not validation against the data.

READY FOR REVIEW