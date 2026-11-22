I changed one rule: Server 2 now starts a customer when at least 3 are waiting, not 5. Nothing else in the model changed. I re-read `CLAUDE.md` from disk and its System description is the same as in round 1, so the only reason for a change is the feedback.

**Files read since my last message:** `feedback/round1.md`, `CLAUDE.md` (System description section), and the top of `sim/simulator.py` to check my edit.

## What changed and why

- **Before:** "Server 2 starts the customer at the head of the queue only if Server 2 is idle and **at least 5 customers are waiting in the queue at that moment**."
- **After:** at least **3** waiting. As before, this counts after Server 1 has taken its customer and includes the customer Server 2 would take.
- **Where:** `S2_THRESHOLD` in `sim/simulator.py`, from 5 to 3.

**Feedback that led to it** (`feedback/round1.md`, Part 1, L4 Server 2 table, lines 53–54):
- With 3 waiting, the real Server 2 started a customer in all 739 cases; the model started none.
- With 4 waiting, the real Server 2 started in all 153 cases; the model started none.
- With 0, 1 or 2 waiting (5,354 decisions), the real Server 2 never started. So the real threshold is exactly 3.
- The first example on line 62 fits this: on day 1, period 3, customer 2 joins with Server 1 busy, the queue reaches 3, and the real Server 2 starts them.
- Every other logic component (admission, queue discipline, Server 1, timing, state bookkeeping) had 0 mismatches, so I left those rules alone. That includes when Server 2 checks: only when it finishes a service or someone joins.

The Part 2 input-model results also point mostly to logic: the importance scores give Logic 0.93 for `y1` and 0.88 for `y2`. Their direction fits this fix. Mean PIT for `y1` is about 0.23–0.30, so the model overpredicted time in system. Mean PIT for `y2` is about 0.66–0.74, so it underpredicted how busy Server 2 is. Both are what a Server 2 that starts too rarely would produce. The arrival and service fits are unchanged, and the parameters in `sim/params.json` are unchanged.

**Debug check:** I reran my made-up scenario in `tmp/debug.py`. Server 2 now starts when the 3rd customer is waiting, and keeps restarting while at least 3 are waiting. Balks at capacity 8 and the recorded end state are still correct.

READY FOR REVIEW
Server 2's start threshold is changed from 5 waiting to 3, based on the round 1 L4 table, where Server 2 always started at 3 or 4 waiting and never below 3. All other rules and input models are unchanged.