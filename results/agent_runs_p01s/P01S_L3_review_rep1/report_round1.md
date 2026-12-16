# Review of round 1

## Problems found

### 1. Capacity is 8 in the system, not 7 (description and simulator)

- **Simulator:** `CAPACITY = 7`. An arrival balks when `len(queue) + busy >= 7`, so at most 7 customers are in the system.
- **Real system:** the help desk holds up to 8 customers. A customer balks only when 8 are already in the system (waiting plus in service). Arrivals are accepted at 7 in the system and the 8th customer is then admitted.
- **Evidence** (`data/events.csv`, in-system count just before each arrival, counted by replaying the log from `data/history.jsonl`):
  - Balks: 114 in total, all with exactly 8 in the system before the arrival. None at 7 or fewer.
  - Accepted arrivals: 162 with exactly 7 in the system before the arrival. None at 8 or more.
  - Example: day 1, period 4, t = 4.008732. Server 1 holds customer 0, Server 2 holds customer 1, and customers 2–6 wait (7 in the system). Customer 7 arrives and is **accepted**. At t = 4.082836, customer 8 arrives with 8 in the system and **balks**.
- **Rule should be:** a customer who arrives when 8 customers are in the system balks; otherwise it joins the queue. Replace "7" with "8" in the description and in the simulator's capacity constant.
- **Effect of the error (as submitted):** over the 240 periods, the simulator produces 286 balks against 114 real. Its `n_balk` differs from the history in many periods (total absolute difference 172).

### 2. Server 2 starts when 3 or more customers are waiting, not 5 (description and simulator)

- **Simulator:** `S2_THRESHOLD = 5`. Server 2 starts only when at least 5 customers are waiting.
- **Real system:** Server 2 starts whenever at least 3 customers are waiting at a check, and never starts with fewer than 3.
- **Evidence:**
  - Replaying the real log (queue reconstructed from `history.jsonl` and the event sequence), Server 2 made 1071 starts. The number waiting just before each start was 3 (739 times), 4 (153), 5 (98), or 6 (81). No start happened with 0, 1 or 2 waiting.
  - At the end of every instant at which events occur, Server 2 is idle with a queue of 0, 1 or 2 (counts 2574, 1665, 1115 respectively). It is never idle with 3 or more waiting, so the check with a threshold of 3 is never missed.
  - Example: day 1, period 3, t = 3.419411. Server 1 is busy, Server 2 is idle, and customers 2, 3 and 4 are waiting. Server 2 starts customer 2 at once. The simulator would leave Server 2 idle here.
  - Under the simulator's rules, Server 2 made only 621 starts against 1071 real, and the Server 2 busy fraction is wrong accordingly.
- **Rule should be:** at each Server 2 check (when Server 2 becomes idle, and when a customer joins the queue), if at least 3 customers are waiting, Server 2 starts. Because Server 1 is busy whenever a queue exists after the dispatch step, "3 waiting" is the same as "4 in the system" when Server 2 is idle. Use whichever form is clearer in the description.

### 3. Server 2 takes the customer at the head of the queue, not the tail (description and simulator)

- **Simulator:** `start_service(queue.pop(), 1, t)`. Server 2 takes the tail, the customer who joined most recently.
- **Real system:** Server 2 takes the customer who has waited longest. Server 1 does the same.
- **Evidence:** in the replay of the real log, all 1071 Server 2 starts took the head of the queue (position 0), and all 3400 Server 1 starts took the head as well. In none of the Server 2 starts was the customer the most recent arrival in the queue.
  - Example: day 1, period 3, t = 5.320308. Customers 6, 7 and 8 wait. Server 2 takes customer 6 (the head), and customer 8 is still waiting.
- **Rule should be:** Server 2 takes the head of the queue (the customer who has waited longest), the same as Server 1.

### Combined check

The three corrections above (capacity 8, Server 2 threshold 3 waiting, Server 2 takes the head) were applied to a scratch replay. The replay takes each recorded period with the recorded arrivals, recorded service requirements and recorded initial state, and compares its event log with `data/events.csv`.

- With the corrected rules, the event log matches the real one exactly in 238 of 240 periods. The other two (day 3 period 5, and day 15 period 5) differ only by one arrival whose time falls within 0.001 minutes of the rounding boundary. The outputs y1, y2 and n_balk recomputed from that replay match the history: maximum error 5e-4 in y1, 8e-5 in y2, and n_balk equal in all 240 periods.
- With the rules as submitted (capacity 7, threshold 5, tail), only 76 of 240 periods match exactly.

## What I checked

- **Simulator log is its own code's output.** Running the submitted `simulator.py` on each recorded period with the recorded arrivals and service times reproduces `model_log/round1.csv` in 236 of 240 periods. The four other periods differ only in the third decimal of a time (rounding ties). So the log is a faithful record of the submitted code.
- **Arrival input model.** `fit.py` computes λ_p = (arrivals including balks in period p over all days) / (450 minutes). The arrival counts in `history.jsonl` equal the number of `arrive` plus `balk` events in `events.csv` in all 240 periods, so balks are correctly included. The values in `params.json` match these formulas. Arrivals within each period are split evenly between the first and second 15 minutes (shares 0.46 to 0.56). Variance-to-mean ratio of counts across the 15 days ranges from 0.4 to 1.5, which is broadly consistent with Poisson arrivals at this sample size. I found no evidence against the Poisson model with piecewise-constant rate.
- **Service input model.** `fit.py` gives μ = 0.30548 and σ = 0.55227 (population standard deviation of ln S, from all 4471 service requirements). These match the values I computed. The lognormal fits the data: the Kolmogorov–Smirnov test on ln S against a normal gives D = 0.015, p = 0.27. The mean log service time is 0.298 for Server 1 and 0.270 for Server 2. The difference (about 1.5 standard errors) is not significant, so one common distribution for both servers is acceptable.
- **Server 1 rule.** Server 1 always takes the head of the queue when it becomes free (3400 of 3400 starts), and no period has Server 1 idle with a waiting customer at the end of an instant. The simulator's Server 1 rule matches.
- **Ordering at the same instant.** In the real log, departures come before dispatch, and dispatch before arrivals. The replay matches this order in 238 of 240 periods, so the simulator's three-step order is correct.
- **Server 2 check moments.** The real starts of Server 2 happen only at arrivals and at Server 2 departures. Starts at Server 1 departures do not trigger a Server 2 start. The simulator uses the same two check moments.
- **Simulator mechanics other than the rules.** The residual-service draw for customers in service at `t_start` (inverse-survival sampling conditioned on S > e) is correct. The departure, dispatch and arrival loop, the time-in-system definition, and the y2 busy-time computation are correct, as shown by the reproduction of the corrected outputs in the combined check.

VERDICT: PROBLEMS FOUND
