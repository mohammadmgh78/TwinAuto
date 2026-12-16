CLAUDE.md is re-read from disk and compared against my build. One rule changed, so I updated the model to match.

**What changed**

- Server 2 start rule. The description now reads: "Server 2 starts a customer only if it is idle and at least 3 customers are waiting in the line at that moment, counting a customer who has just joined the line (customers being served are not counted)." My build had 5. I changed `_S2_MIN_QUEUE` in `sim/simulator.py:13` from 5 to 3.
- The "counting a customer who has just joined" wording needs no code change. The start rules run after the arrival is appended to the queue, so the joining customer is already counted.
- The debug assertion in `tmp/debug_sim.py` was updated from 5 to 3 to match.

**What was compared and found unchanged.** I compared the other rules and input models against the current file, and they match my build. These are the lines I checked:
- Line 37–47: entities, capacity 8, FCFS, the event ordering, and balking when N = 8.
- Line 50: Server 1 rule, applied after every event.
- Line 53 and 55: service and departure, and the simulated window.
- Line 57 and 59: interpretation of the input state, and customer ids.
- Line 62–66: outputs `y1`, `y2`, `n_balk`, and the returned state.
- Line 70 and 72: Poisson arrivals with 16 rates, and exponential service with one rate μ.
- Line 74 and 76: in-service customers without a given total, and the fixed service list.
- Line 117–126 and 128–132: the interface.

**Fit.** The fit does not depend on the Server 2 threshold, so `sim/params.json` is unchanged. μ = 0.6343 per minute, and the 16 λ_p values are as before.

**Check.** `python tmp/debug_sim.py` passes after the change, with the same made-up-input checks as before: ordering, capacity, balking only when full, and Server 2 starting only with at least 3 waiting. I did not validate the model against the history.

**Files read this turn:** `CLAUDE.md` (from disk, in full). I also ran Grep over `sim/simulator.py` and `tmp/debug_sim.py` to find the threshold lines. I edited both files and ran `tmp/debug_sim.py`.

READY FOR REVIEW