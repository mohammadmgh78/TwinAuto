# Review of round 2

## Problems found

None

## What I checked

- **Change from round 1.** `description/round2.md` changes only the Server 2 paragraph: the threshold is now 3 waiting customers (was 5), and Server 2 takes the front of the queue (was the back). The rest of the description is unchanged from round 1. `submission/round2/sim/simulator.py` differs from round 1 only in the threshold constant (`OVERFLOW_THRESHOLD = 3`) and the three places where Server 2 takes `queue.pop(0)` instead of `queue.pop()`, with comments updated to match. `fit.py` and `params.json` are identical to round 1.
- **Replay of the recorded periods.** I ran the round 2 simulator on all 240 periods from the recorded state, with the recorded arrivals and service times. Its event sequence (event type, customer id, server, times, and same-time ordering) matches `data/events.csv` exactly in every period. Its y1, y2 and n_balk match `data/history.jsonl` in every period. So the Server 2 rules (3 waiting, front of queue), the Server 1 rule, the processing order, capacity and balking, and the outputs agree with the data.
- **`model_log/round2.csv`.** It has 13,523 rows, the same count as the real log, and matches `events.csv` in all 240 periods (times to 1e-5, same event sequence). It is consistent with the simulator code.
- **Server 2 rule on the data (for the record).** Round 2 reproduces the evidence from round 1: Server 2 starts exactly when 3 or more customers are waiting (after Server 1's dispatch, including the arriving customer), and the customer it starts is always the one at the front of the queue.
- **Whole-day behaviour with simulated inputs.** I simulated 300 days of 16 periods from empty, carrying state between periods, with fitted arrivals and service times. Per-period averages against the 15 real days:
  - Server 2 busy fraction (y2) is within about 0.04 in every period (for example period 4: 0.607 simulated, 0.585 real; period 10: 0.438 vs 0.398; period 11: 0.692 vs 0.652).
  - Mean time in system (y1) is within about 0.3 in every period (for example period 4: 3.76 vs 3.81; period 8: 2.37 vs 2.65; period 11: 4.04 vs 3.91).
  - Balks: 6.75 per day simulated against 7.60 real. With 2,000 days simulated, the mean is 6.19 with a standard deviation of 4.94 per day. The real 15-day mean has a standard error of about 1.75 (sd 6.79), so the difference is within sampling noise.
- **Input models** (unchanged from round 1, rechecked):
  - λ_p equals the recorded arrivals in period p, balkers included, divided by 30 × 15, with no difference. Arrivals are uniform within each period.
  - Lognormal fit: mu = 0.30548 and sigma = 0.55227 from ln X over all 4,471 requirements. Goodness of fit: KS p = 0.27. Server 1 and Server 2 services have the same distribution (KS p = 0.47), and there is no period effect on ln X (Kruskal–Wallis p = 0.54).
  - `fit()` in `fit.py` reproduces `params.json` exactly.
- **Remaining service of a customer in service.** The conditional draw (total given X > e) matches the truncated lognormal (KS p = 0.70 on 20,000 draws at e = 0.6). On the data, the 225 customers in service at a period start with elapsed time > 0 give a uniform conditional quantile (KS p = 0.27).
- **Balking and capacity.** The simulator balks only when 8 customers are in the system, as in the data. Replaying the recorded periods reproduces all 114 balks.

VERDICT: NO PROBLEM FOUND
