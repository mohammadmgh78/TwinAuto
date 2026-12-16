## Problems found

### 1. Server 2 overflow threshold is 3 waiting customers, not 5

- **What the simulator does.** `simulator.py` starts a customer on Server 2 only when `len(queue) >= OVERFLOW_THRESHOLD` with `OVERFLOW_THRESHOLD = 5` (lines 19 and 208). This follows `description/round1.md` (Start rules, and step 3 of the processing order) and `documents/user_prompt.md`.
- **What the real system does.** Server 2 starts a waiting customer as soon as 3 customers are waiting at the check (after arrivals at that instant, and after Server 1's start). Evidence from `data/events.csv`, reconstructing the queue from the state at each period start and the arrival, start and depart events:
  - 1,071 Server 2 starts in the 15 days. The number waiting at the moment of the start was 3 in 739 cases, 4 in 153, 5 in 98 and 6 in 81. None had fewer than 3.
  - 517 of the 739 cases with 3 waiting were instants where a customer arrived and joined a queue of 2, and Server 2 started at that same instant (for example day 1, period 3, t = 3.419: customer 4 arrives, and customer 2 starts on Server 2 at the same time). So the check happens after the arrival, as the description says.
  - Server 2 was idle at 5,354 instants after processing, and the waiting count at every one of them was 0, 1 or 2. Server 2 never sat idle with 3 or more waiting.
  - Server 1 was always busy whenever a queue existed, so "3 waiting" and "4 in system with Server 1 busy" are the same condition in this data.
- **Effect in the simulator.** I replayed each of the 240 periods (day 1 to 15, periods 0 to 15) from its recorded start state, with the recorded arrivals and service times (`fixed` input). With the builder's code as submitted (threshold 5), 164 of the 240 periods have a different event sequence from `events.csv`. The first divergence is at day 1, period 3, t = 3.419, where the real system starts Server 2 and the simulator does not. Period outputs differ in 164 periods (for example day 1 period 4: simulator y1 = 5.55, n_balk = 5; real y1 = 4.02, n_balk = 4).
- **Aggregate effect (fitted arrivals and service, 200 replications, each period run from its recorded start state):**

  | | total balks | mean y2 | mean y1 |
  |---|---|---|---|
  | Real | 114 | 0.2315 | 2.916 |
  | Simulator as submitted (threshold 5) | 163.7 (SD 21.6) | 0.161 | 3.659 |
  | Same code, threshold 3 | 90.4 (SD 16.8) | 0.240 | 2.931 |

- **What the rule should be.** Server 2 starts the front customer at a check instant when, after the arrivals at that instant and Server 1's start, at least **3** customers are waiting. Replacing 5 with 3 in `simulator.py` line 19 makes all 240 periods reproduce the real event sequence and outputs exactly (see below). The description (`description/round1.md`, Start rules and step 3) and `documents/user_prompt.md` both say 5. The decision maker's note says to follow the evidence where a document clearly disagrees, so the description should change to 3. I did not edit the builder's code (scratch copy with only the constant changed, in `tmp/`).

## What I checked

- **Event logic, replayed exactly.** With Server 2's threshold set to 3 and everything else as submitted, all 240 periods reproduce `events.csv` event by event: the same times to 1e-4, the same customer ids, the same servers, the same arrive/balk/start/depart events. Outputs `y1`, `y2` and `n_balk` match `history.jsonl` in all 240 periods. This covers:
  - capacity 8 and balking (every balk event in the data is reproduced);
  - Server 1 first-come-first-served start rule;
  - the order of processing at one instant (departures, then arrivals, then start checks);
  - non-preemptive service and departures with server number;
  - in-service customers at period start, using their recorded totals;
  - y1 for customers who arrived in earlier periods;
  - the order of same-instant events.
- **Split periods (`t_start` and `t_stop`).** Running each period as 0–15 then 15–30, with the recorded state handed over and the service list advanced past the starts in the first half, gives the same events as the whole-period run in all 240 periods, and the balks and busy time add up.
- **Arrival input model.** `fit.py` computes `λ_p = count_p / (15 × 30)`, which matches `params.json` (for example period 0: 119/450 = 0.2644). Over the 15 days, per-period counts are consistent with Poisson (index-of-dispersion test: no period significant at 5%; lowest p = 0.051 in period 6). Arrival times within each period are consistent with uniform placement (KS p between 0.08 and 0.99). I did not find evidence against the per-period Poisson family. The aggregate balk gap (90 simulated against 114 real) is within about 1.4 SD of the replication spread, so I do not report it as a problem.
- **Service input model.** `fit.py` gives μ = 0.30548 and σ = 0.55227, which I recomputed from the 4,471 `service` values (mean and population SD of the logs). A KS test against the fitted lognormal gives p = 0.27. Server 1 and Server 2 durations (start to depart in the real log) do not differ (two-sample KS p = 0.43), so one distribution for both servers is supported. The log-mean by period ranges from 0.27 to 0.38, which I did not test further.
- **Remaining service of customers in service at `t_start`** (conditional lognormal draw). I read the formula in `simulator.py` lines 35–53 and it matches the description: F(e) by the lognormal CDF, then T = F⁻¹(F(e) + U(1 − F(e))), with the zero-remainder case handled. I did not test this draw numerically. The replay used recorded totals, so it did not exercise this path.
- **Not checked.** The relative order of Server 1 and Server 2 starts at the same instant: the data contain no case where both started at the same time, so the data neither confirm nor refute the order in the description. The simulator follows the description there.

VERDICT: PROBLEMS FOUND
