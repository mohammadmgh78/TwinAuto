The model now matches the re-read System description. Two rules had changed, and I updated the code and docstring to match.

**Files read since my previous message:** `CLAUDE.md` (re-read from disk). The simulator loaded `sim/params.json` at import during the debug run.

**Comparison with the current System description**

- **Changed, line 62:** "Server 2 starts a customer only if it is free **and at least 3 customers are waiting in the queue**". My code had 5, so I changed `SERVER2_THRESHOLD` in `sim/simulator.py` from 5 to 3.
- **Changed, line 64:** "Server 2 takes the customer who has waited longest, i.e. the **head** of the queue (first in, first out), the same as Server 1." My code took the tail (LIFO), so I changed `queue.pop()` to `queue.popleft()`.
- **Unchanged, lines 40 and 46:** capacity 8; balk when "the number in system is already 8 (counted just before the arrival)".
- **Unchanged, lines 57–58:** Server 1 takes the head and has no threshold.
- **Unchanged, lines 63 and 65:** Server 2 checks only on its own departure and on a join; no check after a Server 1 departure.
- **Unchanged, lines 70–75:** processing order and start-rule order.
- **Unchanged, lines 79–81:** `y1`, `y2`, `n_balk` definitions.
- **Unchanged, lines 85–88:** arrival, service and residual-service input models.

The fitting code does not depend on the Server 2 rules, so `sim/params.json` is unchanged and I did not refit it.

**Debug check (on made-up inputs, not the data).** With the new rules, 12 arrivals at t=0.5 give 4 balks, and Server 2 starts customer 1 (the head) at t=0.5 when the 3rd customer joins. At t=10.5, Server 2 frees up with 5 waiting and starts customer 3, the head. The `y1` and `y2` values match my hand calculation of the trace.

READY FOR REVIEW

Summary: Server 2 threshold changed from 5 to 3 waiting, and Server 2 now takes the head of the queue (FIFO) instead of the tail (LIFO). All other rules and input models are unchanged.