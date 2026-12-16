I re-read `CLAUDE.md` from disk. The System description is the same as in my last round, so no rebuild is needed and I made no code changes.

**Comparison, line by line against `sim/simulator.py` as last edited**
- Line 44 (capacity 8, balk when full, never enters the queue) → `n_in_system >= CAPACITY` balks; otherwise the customer is appended to the queue tail.
- Line 50 (Server 1 takes the head when idle) → `server1_rule` pops index 0.
- Line 51 ("at least 3 customers are waiting") → `S2_QUEUE_THRESHOLD = 3`.
- Line 54 (Server 2 takes the head, not the tail) → `server2_rule` uses `queue.pop(0)`.
- Lines 52–53 and 55 (Server 2 checks only on its own completion and on a join; no check after Server 1 starts a customer) → only the Server 2 completion branch and the arrival branch call `server2_rule`.
- Lines 60–63 (completions before arrivals; Server 1 then Server 2) → completion loop over servers `(0, 1)`, then the arrival loop; each arrival applies Server 1 then Server 2.
- Lines 70–72 (`y1`, `y2`, `n_balk` over `[t_start, t_stop)`) → departure-time-minus-arrival mean (NaN if none), Server 2 busy time clipped to the window, balk count.
- Lines 76–80 (Poisson arrivals per period, lognormal service, conditional residual with `u ~ U[F(e),1)`) → `poisson_arrivals`, `rng.lognormal`, `_residual_total`. The fitted parameters in `sim/params.json` are unaffected by the logic.
- Lines 120–134 (state and interface, `record` output) → state inputs, `ids` defaults, `fixed` handling, events list, end-state with elapsed and total.

Nothing differs, so the model stands as built in the last round.

**Files read since my previous message:** `builder/CLAUDE.md` (re-read from disk). I did not re-read the `sim/` files this round; the comparison is against the code as I last wrote and edited it.

READY FOR REVIEW — no changes this round. `sim/simulator.py` (Server 2 threshold 3, head-of-queue start), `sim/fit.py` and `sim/params.json` are unchanged from the last round.