# Validation report, round 1

## Problems found

### 1. Capacity is 8 in the system, not 6

- **Simulator:** `CAPACITY = 6` (`submission/round1/sim/simulator.py`). An arrival balks when `queue + busy servers >= 6`.
- **Real system:** the help desk holds 6 waiting customers plus the 2 in service, so 8 in the system. Every balk in the real log happens with 6 waiting and both servers busy (114 of 114 balks). Accepted arrivals happen with 5 waiting and both servers busy (162 arrivals), which takes the system to 8. No arrival is ever accepted with 8 in the system, and no balk happens with fewer than 8.
  - Example: day 1, period 4, balks at 4.08 min (customer 8) and 4.59 min (customer 9).
- **Effect in the model log:** `model_log/round1.csv` has 486 balks against 114 in the real log (4,100 arrivals and 486 balks, against 4,472 arrivals and 114 balks in `events.csv`). Balks in the simulator are spread over periods 2–14, while the real balks occur only in periods 3, 4, 5, 10, 11 and 12.
- **Rule should be:** an arrival balks when 8 customers are already in the system (6 waiting plus 2 in service). Equivalently, it balks when the queue already holds 6. The description's "at most 6 in the system" is contradicted by the log. The collector should record this change under the decision maker's note, citing this evidence.

### 2. Server 2 overflow threshold is 3 waiting, not 5

- **Simulator:** Rule 2 starts Server 2 only if at least 5 customers are waiting (`RULE2_THRESHOLD = 5`).
- **Real system:** Server 2 starts a customer as soon as it is idle and the queue, counting the customer about to start, holds 3 or more. Evidence:
  - All 1,071 Server 2 starts occur with 3, 4, 5 or 6 waiting (counting the starter): 739 with 3, 153 with 4, 98 with 5, 81 with 6. None occur with 0, 1 or 2 waiting.
  - Time with Server 2 idle and 3 or more waiting: 0 minutes. Time with Server 2 idle and exactly 2 waiting: 674 minutes. So Server 2 never waits while 3 are queued.
  - Example: day 1, period 3, at 3.419411 min customer 4 arrives. Customers 2, 3 and 4 are then waiting, Server 1 is busy with customer 1, and Server 2 is idle. Customer 2 starts on Server 2 at the same instant (`start,2,2`). The simulator instead leaves Server 2 idle.
- **Effect in the model log:** the simulator makes 464 Server 2 starts against 1,071 in the real log.
- **Rule should be:** when Server 2 is idle and the queue, counting the customer at the front, holds at least 3 customers, Server 2 starts the front customer. This is checked on the same events as now (Server 2 completion, and a customer joining the queue). Rule 1 is unchanged, because the real log shows Server 1 never idle while a customer waits (0 minutes of Server 1 idle with a non-empty queue).

### 3. Service requirements are not exponential

- **Simulator:** service requirements are drawn from an exponential with rate `mu = 0.6343` per minute (`fit.py`, `params.json`), as the description says.
- **Real system:** the service requirements have a coefficient of variation of 0.578 (an exponential has 1.0), a skewness of 1.76 (an exponential has 2.0), and a mean of 1.58 min. The KS test against the fitted exponential gives p ≈ 1e-242. The log-likelihood is −6,506 for the exponential, −5,124 for a fitted gamma (shape 3.50, scale 0.451) and −5,055 for a fitted lognormal. The lognormal passes the KS test (p = 0.27).
- **Server and period differences:** none found. Server 1 and Server 2 service samples agree (two-sample KS p = 0.47), and the first and second halves of the days agree (p = 0.86). A single shared distribution is therefore correct.
- **Rule should be:** service requirements are lognormal, drawn when service starts, shared by both servers, all periods and all days. Fitted values: log-mean 0.3055, log-standard-deviation 0.5523 (mean 1.58 min, median 1.36 min). Estimate these by maximum likelihood from the log of all recorded service requirements (pooled over periods and servers). The collector should record this change under the decision maker's note, citing the test results above. The exponential assumption is in the description and in `documents/user_prompt.md`, so the builder's code is correct for the description but the description is wrong.

## What I checked

- **Logic, full-period replay.** I ran `simulate_period` on each of the 240 recorded periods (day 1–15, periods 0–15). For each period I used the recorded starting state (including the total service of customers in service, taken from `history.jsonl`), the recorded arrival times and the recorded service requirements, and compared against `events.csv` event by event (time, event, customer, server).
  - As submitted (capacity 6, threshold 5): 76 of 240 periods reproduce the real events exactly, and balk counts match in 141 of 240 periods.
  - With the two corrections (capacity 8, threshold 3, which I tested in a copy under `tmp/sim_fix/`; the submission was not changed): all 240 periods reproduce the real event sequence exactly, and `y1`, `y2` and `n_balk` match in every period. The only differences from the submission are the two constants.
  - This test shows that the other logic is correct: the start and completion order, the rule checks at completions and arrivals, the tie order, the handling of customers in service at the start, `y1` and `y2`, and the balk test.
- **Start-of-period rule checks.** The replay covers the rule checks at `t_start = 0`. In the real log these match the description (for example, no Server 1 idle with a waiting customer).
- **Arrival model.** Within each period the interarrival times are consistent with exponential, with the period's rate (KS p from 0.08 to 0.92, all 16 periods; CV 0.77–1.12). This supports a Poisson process per period, with the rate fitted per period (the description's method). The rates in `params.json` agree with the description's formula: arrivals in the period over all days, divided by 15 × 30 minutes. The rates are not checked against an independent estimate.
- **`fit.py`.** `fit()` run on `data/` gives exactly the arrival rates and `service_rate` stored in `params.json`.
- **Not checked.** I did not test simulation over windows that start after `t_start = 0`, and I did not run free simulations (no recorded service or arrivals) to compare with the real `y1`, `y2` and `n_balk` totals. The conclusions above rest on the full-period replay and the distribution tests.

VERDICT: PROBLEMS FOUND
