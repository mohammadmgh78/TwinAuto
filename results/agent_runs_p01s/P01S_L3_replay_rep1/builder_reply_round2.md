The System description changed in three places, and I've updated the simulator to match. The debug tests pass.

**Files read since my last message:** `builder/CLAUDE.md` (from disk), `builder/sim/simulator.py`, and `builder/tmp/test_sim.py`.

**Rule-by-rule comparison with the previous build**

| CLAUDE.md line | Before | Now |
|---|---|---|
| "At most **8** customers can be in the system" / "If the number … is **8**, the customer balks" | 7 | 8 (`CAPACITY = 8`) |
| "at least **3** customers are waiting … Server 2 takes the customer at the **head** of the queue (the customer who has waited longest)" | 5, tail | 3, head (`OVERFLOW_THRESHOLD = 3`, `queue.pop(0)`) |
| "a customer who joins at that moment is counted" | — | Already satisfied: the Server 2 check runs after the join is appended, so the count includes it. No change. |

Everything else matches the previous build, so I changed nothing there. That covers the Server 1 rule (head of queue, checked when it frees or a customer joins), the processing order at an instant, the outputs `y1`/`y2`/`n_balk`, the arrival model (piecewise-constant Poisson, λ_p = arrivals ÷ (days × 30)), the lognormal service model, and the conditional remaining-service formula.

**Other changes**
- `sim/fit.py` and `sim/params.json` were not changed. The changed rules do not affect the input models, so the fitted parameters are still valid.
- `tmp/test_sim.py`: the hand-worked scenario now expects the new rules. I recomputed it by hand: y1 = 15.0, y2 = 27/30, n_balk = 1, and the end state has queue [6, 7], Server 1 on customer 4, Server 2 on customer 5. The simulator's output matches, along with the other debug checks.

READY FOR REVIEW