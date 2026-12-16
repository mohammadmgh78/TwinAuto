The description changed, and I rebuilt the simulator to match. Two rules changed; the rest of the System description, including the input models, is unchanged.

**What changed**
1. **Server 2 threshold:** `sim/simulator.py` line 51 now reads "at least 3 customers are waiting". `S2_QUEUE_THRESHOLD` was 5 and is now 3.
2. **Server 2 takes the head, not the tail:** line 54 now reads "it takes the customer at the **head** of the queue… exactly as Server 1 does". `server2_rule` now uses `queue.pop(0)` where it used `queue.pop()`.

**What I compared and found unchanged**
- Line 44–46 (capacity 8, balking, tail join): matches.
- Line 50 (Server 1 takes head): matches.
- Line 53, 55–56 (Server 2 check moments, no other checks, idle stays idle): matches.
- Lines 60–64 (order of processing): matches.
- Lines 68–72 (outputs): matches.
- Lines 76–80 (arrival, service and residual models): matches. `sim/params.json` is unaffected, since fit uses only the recorded inputs.
- Lines 120–136 (interface): matches.

**Debug checks**
I updated `tmp/debug_logic.py` to the new rules and reran it. Unit scenarios and 300 random runs all pass.
- Server 2 now starts on the 3rd queued customer, taking the head (customer 1 at t=4).
- A Server 2 completion takes the head of the queue.
- A Server 1 completion still does not trigger a Server 2 check.

No goodness-of-fit or history comparison was run.

**Files read since my previous message:** `builder/CLAUDE.md` (re-read from disk). I edited `sim/simulator.py` and `tmp/debug_logic.py`, and I did not read `data/` or `events.csv` in this round.

READY FOR REVIEW — rebuilt `sim/simulator.py` for Server 2 threshold 3 and head-of-queue service; `sim/fit.py` and `sim/params.json` unchanged.