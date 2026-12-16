Rebuilt for the updated System description. The re-read of `CLAUDE.md` from disk found three rule changes, and all three are now in `sim/simulator.py`.

**Differences from the previous build**

1. Capacity. Was: "At most 7 customers can be in the system at any time." Now: "At most 8 customers can be in the system at any time." Balking is now at "the number in system is already 8". Changed to `CAPACITY = 8`.
2. Server 2 threshold. Was: "at least 5 customers are waiting in the queue." Now: "at least 3 customers are waiting in the queue." Changed to `SERVER2_MIN_WAITING = 3`.
3. Server 2 takes the front. Was: "it takes the customer at the tail of the queue, the one who joined the queue most recently." Now: "it takes the customer at the front of the queue." Also new: "Queue discipline. The queue is first-come, first-served ... A server that starts a customer always takes the customer at the front of the queue." Server 2 now uses `popleft()`, the same as Server 1.

**Compared and unchanged:** the arrivals, service and remaining-service input models; the processing order; the start rules' trigger moments (Server 1 after completions and joins; Server 2 only after its own completion and after a join); the time window; the output definitions; the `fit`/`simulate_period` interface; and the `fit.py` logic. `fit.py` needed no change, so `sim/params.json` is unchanged.

**Debug tests (`tmp/test_sim.py`, all pass):** updated for the new rules.
- Balking now happens at the 9th arrival (id 8), with capacity 8.
- Server 2 starts on the 4th arrival (3 waiting) and takes the front customer (id 1), not the tail.
- Server 2 does not start with 2 waiting.
- Random runs never exceed 8 in system.

Test 7 is still weak: the in-service customer happened to finish inside the window, so the conditional draw's value is not checked directly.

No validation was run: no PIT/KS/Wasserstein on outputs, and no comparison with `events.csv`.

**Files read since my last message:** `builder/CLAUDE.md` (re-read from disk), `builder/sim/simulator.py`, `builder/tmp/test_sim.py`.

READY FOR REVIEW — rebuilt `sim/simulator.py` (capacity 8, Server 2 threshold 3, Server 2 takes the queue front) and updated `tmp/test_sim.py`.