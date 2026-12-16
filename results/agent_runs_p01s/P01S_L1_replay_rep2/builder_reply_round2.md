I re-read `CLAUDE.md` from disk and compared it with the model. One rule changed, and I've updated the model to match.

**What changed:** The Server 2 threshold went from 5 to 3. The current lines are:
- Line 45: "Server 2 starts a customer only if at least 3 customers are waiting in the queue at that moment."
- Line 47: "The count of 3 includes that customer."
- Line 49: "if Server 2 is idle and at least 3 customers are waiting…"

I changed `S2_THRESHOLD` in `sim/simulator.py` from 5 to 3. That one constant drives all three places in the rule. I also updated the debug tests in `tmp/test_sim.py` that assumed 5. They now check that Server 2 does not start with 2 waiting and does start with 3 waiting, including the case where the third waiting customer is the new arrival.

**Nothing else differs.** I compared the logic, the order of processing, the balk rule, the Server 1 rule, service, departure, initial state, window, outputs, recorded events and state, both input models, and the interface against my implementation. The lines I compared are unchanged from the earlier version. The fit is unaffected because the threshold is not a fitted parameter, so `sim/params.json` is unchanged.

**Debug checks:** `python tmp/test_sim.py` passes all five checks. These use made-up inputs only; I did not validate against the history.

**Files read since my last message:** `builder/CLAUDE.md` (full read from disk).

**Files changed:** `sim/simulator.py`, `tmp/test_sim.py`.

READY FOR REVIEW. Summary: Server 2 threshold changed from 5 to 3 in the simulator, with debug tests updated; no other System description differences found.