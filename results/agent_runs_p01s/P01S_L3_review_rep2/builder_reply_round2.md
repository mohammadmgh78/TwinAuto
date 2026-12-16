The System description changed, so I updated the simulator. Three rules differed from what I had built, and everything else matched.

**Files read since my last message:** `CLAUDE.md` (re-read from disk), `sim/simulator.py`, `tmp/smoke.py`. I also edited `sim/simulator.py` and `tmp/smoke.py`. I did not read `sim/fit.py` or `data/`.

**What changed in the System description, and what I did**

1. Capacity: "At most 8 customers can be in the system" (was 7). I changed `CAPACITY` from 7 to 8. The description also says the count is taken "after all departures at the same instant have been processed". My loop already processes all departures at `t` before arrivals, so no code change was needed for that wording.
2. Server 2 threshold: "at least 3 customers are waiting" (was 5). I changed `OVERFLOW_QUEUE` from 5 to 3. This applies to both the departure check and the arrival check.
3. Server 2 queue discipline: "removes the customer at the **front** of the queue" (was back). I changed `queue.pop()` to `queue.popleft()` in both places Server 2 starts a customer.

Lines I compared, unchanged: Server 1 takes the front; the order of checks on joining (Server 1, then Server 2); the same-instant order; the simulation window; the customer ids; the output definitions; the arrival and service input models (a)–(d); the `fit` output.

**Refit:** `fit()` does not depend on any of the changed rules, so `sim/params.json` is unchanged.

**Debug check:** `tmp/smoke.py` now checks against 8, 3 and front-of-queue. All checks pass, including a Server 2 start with 3 waiting that takes the front customer (id 0 at t=1.5).

READY FOR REVIEW

Changes this round: `CAPACITY` 7→8, `OVERFLOW_QUEUE` 5→3, Server 2 takes the queue front instead of the back. Parameters and `fit.py` are unchanged.