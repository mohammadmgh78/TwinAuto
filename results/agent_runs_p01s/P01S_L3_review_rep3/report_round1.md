## Problems found

### 1. Capacity is 8 in the real help desk, not 7

- **Description (Logic, Entities and capacity; Arrivals and balking):** at most 7 customers in the system; an arrival with N = 7 balks.
- **Simulator:** `CAPACITY = 7`; an arrival balks when `n_in >= 7`.
- **Real system:** the limit is 8.
  - Replaying `data/events.csv` (with the in-system customers at each period start taken from `history.jsonl`), the number in system reaches 8 after 162 joins and never 9. No arrival balks below 8 in system: all 114 balks in the log occur at N = 8 (before the balk). No join ever takes N above 8.
  - Example: day 1, period 4, t = 4.008732: an arrival joins and the system holds 8 customers.
- **Rule should be:** at most 8 customers in the system (waiting plus in service). An arrival with N = 8 balks; an arrival with N ≤ 7 joins.
- **Effect in the simulator:** round-1 `model_log/round1.csv` has 286 balks against 114 real balks (same 4586 arrivals in both logs), and 4175 service starts against 4471 real.

### 2. Server 2 starts when at least 3 customers are waiting, not 5

- **Description (Server 2 rule):** Server 2 starts only if at least 5 customers are waiting at the check.
- **Simulator:** `OVERFLOW_THRESHOLD = 5`.
- **Real system:** Server 2 starts with 3 waiting or more.
  - I reconstructed the queue at every Server 2 check (Server 2 idle, after Server 1's rule has been applied at the same instant). Result, (number waiting, Server 2 started?) → count:
    - (0, no) 896; (1, no) 1067; (2, no) 1115 — Server 2 never starts with 2 or fewer waiting, even though it is idle at each of these checks;
    - (3, yes) 739; (4, yes) 153; (5, yes) 98; (6, yes) 81.
  - Example: day 1, period 3, t = 3.419411: customer 4 arrives while Server 1 is busy and customers 2, 3, 4 are waiting (3 waiting). Server 2 is idle and starts customer 2 at that instant. The simulator would not start Server 2 here (3 < 5).
- **Rule should be:** at each Server 2 check, if Server 2 is idle and at least 3 customers are waiting (counted after the Server 1 rule, as now), Server 2 starts. Checks are unchanged: Server 2 free, and a customer joins.

### 3. Server 2 takes the head of the queue (longest waiting), not the tail

- **Description (Server 2 rule):** Server 2 removes the customer at the tail of the queue (joined most recently).
- **Simulator:** `self.queue.pop()` (tail).
- **Real system:** head of the queue, in all 1071 Server 2 starts in the log. Zero starts take the tail. The two differ whenever at least 2 are waiting, and all the real Server 2 starts had at least 3 waiting.
  - Example: day 1, period 3, t = 3.419411 (above): Server 2 starts customer 2, the longest-waiting customer. Customer 4, who joined at the same instant, is the tail and stays in the queue.
  - Server 1 takes the head in all 3400 of its starts, which agrees with the description.
- **Rule should be:** Server 2 removes the customer at the head of the queue (the one who has waited longest), the same as Server 1. Both servers are FIFO.

### Evidence that the three corrections reproduce the real system

To test the rule changes, I ran the round-1 simulator code (unchanged, from `submission/round1/sim`) in a scratch script under `tmp/`, with only the three constants/rules above changed in that process, on all 240 recorded periods. Each period starts from its recorded state, with the recorded arrivals and service requirements. Customers in service at a period start get their remaining time from the real depart time, because the history does not record it.

- Event sequence (type, customer, server, and times within 2e-6): identical to `events.csv` in all 240 periods.
- Balk count: equal to `n_balk` in all 240 periods.
- y2: equal to the recorded y2 in all 240 periods.
- y1: equal to the real mean sojourn in the 66 periods where no customer present at the period start departs in the period. The other periods were not checked for y1 because their arrival times are not recorded.

With the round-1 rules as written, the same run gives: 164 of 240 periods with an event sequence different from the real one, 68 periods with a different balk count, and 164 periods with a different y2.

## What I checked

- **Rules that match the data (no change needed):**
  - Server 1 takes the head of the queue whenever it is idle; no Server 1 start with a non-head customer; no Server 1 idle with a customer waiting.
  - Server 2 never starts while busy; Server 2 is never started with Server 1 idle and a customer waiting.
  - Order of processing at equal times: completions before arrivals, Server 1 before Server 2, arrivals in order. Once the three rules above are changed, the simulated event order matches the real log exactly in all 240 periods, including ties (for example two departures at the same instant).
  - Balking: never a balk below the limit in the real data; balks are not counted as in-system.
  - The simulator code follows the description as written: arrivals (balks included), the Server 1 and Server 2 rules (apart from the three points above), the definitions of y1, y2 and n_balk over the window, and the handling of customers in service at the period start (elapsed time, remaining time, the state output). I found no implementation defect beyond the description's errors; the discrepancies come from the description. I did not fully re-derive the `t_start`/`t_stop` window logic; it was not exercised by the round-1 model_log, which runs whole periods.
- **Arrivals (input model):** per-period counts (16 periods, 15 days) have variance/mean between 0.40 and 1.52, consistent with Poisson, with no pooling needed. The fitted rate (count / (15 × 30)) is the MLE per period as described.
- **Service (input model):**
  - Service time by server (depart − start, customers who start and depart within the log): Server 1 mean of log 0.298, Server 2 0.270; two-sample KS on log service p = 0.43; Welch t on log service p = 0.16. No evidence that the two servers differ, so one distribution for both is consistent with the data.
  - Pooled lognormal (μ = 0.3055, σ = 0.5523): KS against the 4471 recorded service requirements, p = 0.27. The fit is consistent with the data.
- **`fit.py` and `params.json`:** the arrival rates and lognormal parameters are reproduced by the fit code from `history.jsonl`; the params file matches.
- **`model_log/round1.csv`:** arrivals total 4586 (4300 arrive + 286 balk), the same as the real log (4472 + 114), so the recorded arrivals were used. I did not check the log byte-for-byte against a fresh run, because the remaining service of customers in service at each period start is drawn from the random generator and the saved log does not record those draws.

VERDICT: PROBLEMS FOUND
