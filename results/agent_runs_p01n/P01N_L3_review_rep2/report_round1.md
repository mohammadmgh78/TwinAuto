# Validation report, round 1

Scope: `description/round1.md`, `submission/round1/sim/` (`simulator.py`, `fit.py`, `params.json`), `model_log/round1.csv`, checked against `data/events.csv` and `data/history.jsonl` (days 1–15). Scratch scripts are in `tmp/` (`replay.py` is the main check).

## Problems found

### 1. System capacity is 8, not 6

- **Description and simulator:** at most 6 customers in the system (waiting plus in service). An arrival when 6 are present balks. The simulator uses `CAPACITY = 6`.
- **Real system:** the capacity is 8. Balks happen only when 8 are present.
  - Accepted arrivals by number in system just before the arrival: 0: 851, 1: 885, 2: 851, 3: 746, 4: 470, 5: 297, 6: 210, 7: 162.
  - Balks by number in system just before the balk: 8: 114 of 114. None at 6 or 7.
  - Maximum number in system observed: 8.
- **Example:** day 1, period 4. Arrivals at 3.81 and 4.01 minutes are accepted with 6 and 7 present. A balk at 4.08 minutes occurs with 8 present.
- **Evidence from replay:** with the recorded arrivals, service times and start states, the replay of each of the 240 periods reproduces the real event log exactly (same events, same times within 1e-4) only with capacity 8 and the Server 2 threshold of 3 (see problem 2). Capacity 6 with threshold 5 mismatches in 164 of 240 periods. Capacity 7 mismatches in 42 periods, and capacity 9 in 31, so the capacity is pinned at 8 once the threshold is 3.
- **Effect in the round-1 model log:** 486 balks against 114 real, with the same 4,586 total arrivals (arrivals plus balks match the real count).
- **Rule should be:** a customer who arrives when 8 customers are in the system (waiting plus in service on both servers) balks. Otherwise the customer joins the queue.
- The decision maker's note allows the evidence to override the document. The collector should record this change in `conversation.md` as taken under that note.

### 2. Server 2 starts when at least 3 are in the queue, not 5

- **Description and simulator:** Server 2 starts the front customer only if at least 5 customers are waiting, checked at its service completion and at each join while it is idle.
- **Real system:** the threshold counts the customer about to start. In the real log, the queue length including that customer at each Server 2 start is:
  - 3: 739 starts, 4: 153, 5: 98, 6: 81. Never below 3.
  - Example: day 1, period 3, time 3.42 minutes. Server 2 starts with 3 waiting.
- Immediately after each instant, Server 2 is idle with a queue of length 0 (2,574 instants), 1 (1,665) or 2 (1,115). It is never idle with 3 or more waiting. So whenever the queue reaches 3 with Server 2 idle, Server 2 starts.
- **Evidence from replay:** threshold 3 with capacity 8 reproduces all 240 periods exactly. With capacity 8, threshold 4 mismatches in 164 periods and threshold 2 in 207.
- **Effect in the round-1 model log:** 464 Server 2 starts against 1,071 real. Mean Server 2 utilisation is 0.104 in the model log against 0.232 in the real data (computed from the event log; it matches the `y2` field of `history.jsonl` exactly).
- **Rule should be:** when Server 2 is idle (at its service completion, or when a customer joins the queue), if at least 3 customers are waiting (the front one included), Server 2 starts the front customer. Otherwise it stays idle.

### 3. Service times are not exponential

- **Description and simulator:** service requirements are exponential with a single rate mu, mean 1/mu = 1.577 minutes. `fit.py` estimates mu = 1 / mean.
- **Real data** (4,471 service requirements):
  - Mean 1.577, coefficient of variation 0.578. An exponential has CV 1.
  - Fraction below 0.2 × mean: 0.42%. Exponential predicts 18.1%.
  - Fraction above 2 × mean: 6.1%. Exponential predicts 13.5%.
  - Quantiles 5/10/25/50/75/90/95%: 0.54, 0.66, 0.93, 1.38, 1.98, 2.74, 3.31 minutes.
  - Kolmogorov–Smirnov distance from the fitted exponential: D = 0.248 (p effectively 0).
- **Candidate fits (Kolmogorov–Smirnov, n = 4,471):**
  - Lognormal, MLE log-mean 0.3055, log-sd 0.5523: D = 0.015. This is below the 5% critical value of about 0.021.
  - Gamma, MLE shape 3.50, scale 0.451: D = 0.027.
  - Uniform on (0, 2 × mean) and Erlang-2: D = 0.124 and 0.109.
- Server 1 and Server 2 service means are close (1.561 and 1.530), so one shared distribution is reasonable. Period means range from 1.51 to 1.70 with no clear trend, so one distribution for all periods is reasonable.
- **Rule should be:** service requirements are drawn from a lognormal distribution with log-mean 0.3055 and log-sd 0.5523 (mean 1.58 minutes), the same for both servers and every period. `fit.py` should estimate these two parameters by maximum likelihood (the mean of the logs and the standard deviation of the logs). A customer in service at `t_start` with `total` not given should get its remaining time from the conditional distribution given the elapsed time, not a fresh draw independent of the elapsed time. The description's "fresh exponential" rule for elapsed service must change accordingly.
- The replay check above used recorded service times, so it does not test the service distribution. The distribution finding rests on the data directly.

## What I checked

- **Arrivals (input model):** the `fit.py` rate per period is arrivals (balkers included) divided by 15 × 30 minutes, which is the MLE for a Poisson process, and it matches the stated rule. Arrival counts include balkers, consistent with the event log (4,472 arrive + 114 balk = 4,586 arrivals). Rate-normalised inter-arrival times have Kolmogorov–Smirnov D = 0.024 against Exp(1) (5% critical value about 0.020). This is borderline and not a clear rejection, so I do not report the arrival process as a problem. Day-to-day count dispersion per period is around 1 (range 0.4 to 1.5 on 15 days), which is consistent with Poisson.
- **Order of processing and ties:** the replay (`tmp/replay.py`) matches the real log exactly in all 240 periods under the corrected rules (capacity 8, threshold 3). This confirms departures before arrivals, Server 1 before Server 2, and the rule order.
- **Server 1 rule:** after every instant, Server 1 is never idle while the queue is non-empty (0 violations). Server 1 starts with a queue of 1 to 6 waiting, so it is not restricted.
- **FCFS:** the replay pops the front of the queue at each start and matches the recorded customer ids exactly.
- **Capacity counting:** the number in system counts both servers (waiting plus in service), as the description says. The replay agrees with this.
- **Carry-over between periods:** the period-start states in `history.jsonl` are consistent with the event counts of the previous period in all checked cases.
- **Mechanics of `simulator.py`:** the code implements the description as written (capacity 6, threshold 5, same event ordering, Server 2 busy time counted across the window boundary, `y2` = busy fraction over the window). The problems above come from the description's rules, not from coding errors in the simulator. I did not run the round-1 simulator directly. I used its model log, which has the same arrivals and service as the real data.
- **`fit.py`:** the arrival-rate and service-rate estimators are correct for the stated models. Both need to change once problems 1 to 3 are fixed (the service fit in particular).
- **Event counts in the model log:** arrivals plus balks equal the real total, so the arrival inputs are correctly used. The differences are in balks, Server 2 starts and utilisation, as explained above.

VERDICT: PROBLEMS FOUND
