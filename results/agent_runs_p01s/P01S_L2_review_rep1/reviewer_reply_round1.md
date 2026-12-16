I wrote `reports/round1.md`. The builder's simulator does not reproduce the real help desk: it gets Server 2's rule wrong in two ways.

**Problems found**

1. **Server 2 threshold is 3 waiting, not 5.** Server 2 starts whenever at least 3 customers are waiting, counting a customer who has just arrived. The log has 1,071 Server 2 starts, with 3, 4, 5 or 6 waiting before each, and never with 0–2. It is idle with 3 or more waiting never.
2. **Server 2 takes the head of the queue, not the tail.** All 1,071 starts took queue position 0, the customer who has waited longest. For example, on day 1, period 3 at t = 3.419, the queue was [2, 3, 4] and Server 2 started customer 2.

**Effect:** Replaying the 240 recorded periods with their recorded states, arrivals and service times, the builder's simulator matches the recording in only 76 periods. Mean y1 error is +0.71 minutes. Changing only the two Server 2 rules in a scratch copy in `tmp/` makes all 240 periods match exactly.

**Input models pass.** The service fit (lognormal, same for both servers) and the arrival rates per period check out. Arrival times are uniform within each period. A free run of the random inputs gives 89 expected balks against 114 recorded, which is within normal variation (p ≈ 0.08), so I did not report it.

The builder's code and its model log agree with each other; the gap is between the description and the real system. The residual-service draw is correct by reading, but the data never exercise it, since every recorded in-service state already has its total.

VERDICT: PROBLEMS FOUND