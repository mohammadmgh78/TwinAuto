# Review of round 1

## Problems found

### 1. Server 2 starts at 3 waiting customers, not 5

- **Description (round 1, Logic, Server 2) and simulator:** Server 2 starts a customer only if at least 5 customers are waiting at the check (`OVERFLOW_THRESHOLD = 5`, check `len(queue) >= 5`).
- **Real system:** Server 2 starts a customer when it is idle and at least **3** customers are waiting, the queue being counted after Server 1's dispatch for that arrival and including the customer who has just joined.
- **Evidence (15 days, all 16 periods, events.csv):**
  - At the 1,115 checks where Server 2 was idle and exactly 2 customers were waiting (827 at arrivals, 288 at Server 2 completions), Server 2 never started a customer.
  - Every check with 3 or more waiting and Server 2 idle led to a start. The 1,071 Server 2 starts were made at queue lengths of 3 (739), 4 (153), 5 (98) and 6 (81).
  - Example: day 1, period 3, t = 3.419411. Customer 4 joins while Server 1 serves customer 1 and customers 2, 3, 4 are waiting. Server 2 starts customer 2 at once. The simulator does not start anyone there, because it needs 5 waiting.
  - Effect: with the simulator's rule, the model log differs from the real log in 164 of 240 periods when replayed from the recorded state, arrivals and service times. Balks are wrong in 37 of those periods.
- **Rule:** Server 2, when idle, starts a customer at a check (a Server 2 completion, or a customer joining the queue after Server 1's dispatch) whenever at least **3** customers are waiting.

### 2. Server 2 takes the front of the queue, not the back

- **Description and simulator:** Server 2 takes the customer who joined the queue most recently (`queue.pop()`, the back).
- **Real system:** Server 2 takes the customer at the **front** of the queue, the one who has waited longest, the same as Server 1.
- **Evidence:** All 1,071 Server 2 starts in events.csv took the customer at the front of the queue (position 0). For example, day 1, period 3, t = 3.419411: the queue is [2, 3, 4] and Server 2 starts customer 2, not customer 4.
- **Rule:** When Server 2 starts a customer, it takes the front of the queue (the customer who has waited longest).

### Combined effect (300 replications of a whole 16-period day from empty, carrying the state between periods)

| | Real (15 days) | Round 1 simulator |
|---|---|---|
| Balks per day | 7.60 | 13.14 |
| Server 2 busy fraction, period 4 / 11 | 0.585 / 0.652 | 0.526 / 0.573 |
| Mean time in system, period 5 / 11 | 3.74 / 3.91 | 5.40 / 5.34 |

Both defects go in the same direction: Server 2 is used too little, so the queue builds and customers balk and wait longer. With the two rules above, the simulator is close to the real system on these aggregates (balks 6.75 per day; period 4 and 11 Server 2 busy 0.607 and 0.692, real 0.585 and 0.652; mean time in system 3.76 and 4.04, real 3.81 and 3.91).

The round 1 simulator follows the description exactly, so the fault is in the description, not in the builder's code.

## What I checked

- **Processing order, Server 1 rule.** All 3,400 Server 1 starts took the front of the queue. A scratch copy of the round 1 simulator, changed only in the two Server 2 rules above, reproduces the recorded event sequence of all 240 periods exactly: event types, customer ids, servers, times and same-time ordering (completions before arrivals, Server 1 before Server 2). So the rest of the logic (processing order, Server 1 dispatch, completion and arrival handling) agrees with the data.
- **Capacity and balking.** All 114 balks occurred with 8 in the system, and every admitted arrival found 0 to 7 in the system. Balk counts reproduce history for all 240 periods.
- **Outputs.** y1 (mean time in system of customers departing in the period) and y2 (fraction of the period Server 2 is busy) recomputed from the events agree with history.jsonl for all 240 periods (max abs difference 4.5e-7 for y1 and 8.4e-8 for y2, rounding only).
- **Service data.** The 4,471 service requirements in history.jsonl match the 4,471 start events. For the 4,241 services that finish within their period, depart time minus start time equals the recorded requirement (max error 1e-6).
- **Service model.** The lognormal fit (mu = 0.30548, sigma = 0.55227, from ln X) matches the MLE. Kolmogorov–Smirnov test against the fitted lognormal: p = 0.27. Server 1 and Server 2 services have the same distribution (two-sample KS on ln X: p = 0.47). No period effect on ln X (Kruskal–Wallis over 16 periods: p = 0.54). `fit()` reproduces `params.json` exactly.
- **Arrival model.** lambda_p equals the recorded arrivals in period p (balkers included, 4,586 in total = 4,472 admitted + 114 balked) divided by 30 × 15, with no difference. Arrivals are uniform within each period (KS against uniform on the 30-minute window: p ≥ 0.084 for all 16 periods). I did not separately test exponential inter-arrival times.
- **Remaining service of a customer in service.** The simulator draws the total from the lognormal conditioned on exceeding the elapsed time; in a test with e = 0.6 all draws exceed e and match the truncated lognormal (KS p = 0.70). On the data, 225 customers in service at a period start with elapsed time > 0 give a conditional quantile (F(total) − F(e)) / (1 − F(e)) that is uniform (KS p = 0.27).
- **Simulation without recorded inputs.** The simulator runs with fitted arrivals and service and with state carried between periods, without errors.

VERDICT: PROBLEMS FOUND
