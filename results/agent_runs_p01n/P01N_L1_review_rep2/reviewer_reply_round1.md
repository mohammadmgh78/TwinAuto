Round 1 review is written to `reports/round1.md`. The simulator's logic is right except for one rule, and that rule is wrong in the description, which the builder followed faithfully.

**Problem: the Server 2 threshold is 3, not 5.** The description (and `_S2_THRESHOLD = 5` in the simulator) says Server 2 starts only when at least 5 customers are waiting. In the real log, Server 2 starts whenever 3 are waiting at a check moment, and never with fewer. Over the 15 days:
- Server 2 never stays idle with 3 or more waiting.
- Replaying the 240 recorded periods with the submitted code, 164 differ from the real event log. With the threshold changed to 3 in a scratch copy, all 240 match event for event, including y1, y2 and n_balk.
- Free-running with fitted inputs, the Server 2 busy fraction is too low in every busy period at threshold 5 (period 11: real 0.652, simulated 0.542) and agrees at threshold 3 (0.664).

The rule should be: after the Server 1 rule, Server 2 starts the front customer if at least 3 customers are waiting, counting that customer. Server 1 is always busy whenever the queue is non-empty, so this is the same as "at least 4 in the system". The data cannot distinguish these forms, and they give the same results.

**Checked and found correct:**
- Event logic: order at the same instant, Server 1 rule, capacity 8 and balking, service start and departure times, ids, window handling, and the recorded state at t_stop.
- Arrival input: rates match the fit, and inter-arrival gaps are consistent with exponential gaps.
- Service input: the lognormal fit holds, and Server 1 and Server 2 match.
- Remaining service for customers in service at t_start: the conditional formula is correct against the recorded totals.
- `model_log/round1.csv` is exactly what the submitted code produces.

**Watch item (not reported as a problem):** with random arrivals and service, the balk counts in periods 4 and 5 are lower than real (2.47 vs 1.46 and 1.40 vs 0.81 per day). The balk logic itself is exact on recorded inputs. The tail probabilities are about 2% and 3%, which could be chance across 16 periods, so the report asks for a re-check after the threshold fix.

Scratch scripts are in `tmp/`. Nothing in the protected folders was changed.

VERDICT: PROBLEMS FOUND