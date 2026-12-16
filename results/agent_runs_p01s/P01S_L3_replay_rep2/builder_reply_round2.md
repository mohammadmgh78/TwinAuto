The model is rebuilt to the current System description. Three rules changed, and I updated the simulator to match each one.

**Files read since my previous message:**
- `CLAUDE.md` (read from disk)
- `sim/simulator.py` (two line ranges, to edit)
- `sim/params.json` (loaded by the simulator during the debug run)

I also edited `tmp/test_sim.py`, which I had written earlier, and I did not read `data/`.

**Differences found, and what changed**

| Rule | Was | Now (quoted from CLAUDE.md) |
|---|---|---|
| Capacity (line 37, 39, 53) | 7 | "At most 8 customers can be in the system" / "balk if it is 8" |
| Server 2 threshold (line 45, 49) | at least 5 | "Server 2 starts a customer only if at least 3 customers are waiting" |
| Server 2 queue discipline (line 49) | back of the queue | "Server 2 takes the customer at the front of the queue (the customer who has waited longest)" |

In `sim/simulator.py` I changed `CAPACITY` from 7 to 8, `S2_THRESHOLD` from 5 to 3, and the Server 2 start from `queue.pop()` to `queue.popleft()`.

**Input models: no difference.** Lines 66–70 still specify the Poisson arrivals, the lognormal service with one `(mu, sigma)`, and the conditional-lognormal remaining service. My implementation matches them. The fit does not depend on capacity or the Server 2 rule, so I kept the existing `sim/params.json` rather than refitting.

**Debug results (made-up inputs, `tmp/test_sim.py`)**
- Test 1 matches my hand calculation. Server 2 starts customer 1 at t=4, one arrival balks at t=9 (`n_balk` = 1), and y2 = 26/30 = 0.8667.
- Test 2 gives y1 = 3.5. My earlier expectation of 2.5 was an arithmetic error: customer 1 waits 2.0 minutes and has a sojourn of 4.5, so the mean of 2.5 and 4.5 is 3.5.
- Test 3 runs from a state with unknown service totals, and the recorded end state is well-formed.

READY FOR REVIEW