Rebuilt for the current System description. CLAUDE.md differed from my first build in four places, and I changed the model for each.

**Files read since my last message:** `CLAUDE.md` (from disk), and `sim/simulator.py` (lines 1–15 and 118–157). I also ran `tmp/smoke.py` (already written, not re-read).

**What changed**

1. **Capacity 7 → 8.** Line 39: "At most 8 customers may be in the system". Line 42: "if N = 8, the customer balks". Line 43: "otherwise (N ≤ 7) the customer joins". `CAPACITY = 8`.
2. **Server 2 threshold 5 → 3.** Line 51: "at least 3 customers are waiting". Line 54: "fewer than 3 customers are waiting". `OVERFLOW_THRESHOLD = 3`.
3. **Server 2 takes the head of the queue, not the tail.** Line 51: "it removes the customer at the head of the queue … as Server 1 does". Line 45: "Both servers take the customer at the head of the queue … first-come, first-served". Changed `queue.pop()` to `queue.popleft()`.
4. **Queue discipline text (line 45)** is now stated for both servers; the code already used FIFO for Server 1.

**Unchanged (checked against the file):** Server 1 rule (line 49); the trigger lists for Server 2 (lines 52–54: no check on balks or on Server 1 takes); processing order (lines 56–58); outputs (lines 62–66); arrival and service input models and fitting (lines 70–79); the interface and the `params.json` loading (lines 97–135). `sim/fit.py` and `sim/params.json` need no change, since the fitted parameters do not depend on these rules.

**Smoke test (`tmp/smoke.py`, made-up inputs).** Fixed arrivals at 0, 0.1, …, 0.7, 1.0 and service 10 min each. I worked out the expected result by hand: one balk at t = 1.0 (N = 8), Server 2 takes customer 1 at 0.3 and customer 3 at 10.3, and departures in the window are at 10, 10.3, 20 and 20.3 with y1 = 15.0. The run gives `n_balk` = 1 and y1 = 15.0, and y2 = 0.99. My hand estimate of y2 was 2/3, but I left out the last Server 2 service (started at 20.3, running to the window end at 30), which adds 9.7 minutes. Total busy time is 29.7 minutes, so 0.99 is correct. The recorded events and end state look right too.

READY FOR REVIEW — rebuilt `sim/simulator.py` for capacity 8, Server 2 threshold 3 and head-of-queue overflow. `sim/fit.py` and `sim/params.json` are unchanged.