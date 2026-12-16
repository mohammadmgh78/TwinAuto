## Problems found

### 1. Server 2 overflow threshold is 3 waiting, not 5 (logic)

- **Simulator:** `S2_THRESHOLD = 5` (`submission/round1/sim/simulator.py:19`, used in `dispatch`, line 127). Server 2 starts the front customer only when at least 5 customers are in the queue.
- **Real system:** Server 2 starts when at least **3** customers are waiting in the queue, counting the customer that starts. Evidence from `data/events.csv`, replayed event by event:
  - Queue length just before each Server 2 start (after any Server 1 start at the same time): 3 customers 739 times, 4 times 153, 5 times 98, 6 times 81 (1071 Server 2 starts in total). No Server 2 start happens at a queue of 0–2.
  - Server 2 idle with the queue settled after all events at a given time: queue 0 in 2574 cases, 1 in 1665, 2 in 1115, and **never 3 or more**. So a queue of 3 always triggers a start and a queue of 2 never does.
  - Example: day 1, period 3, t = 3.419 (queue 3, Server 2 idle, Server 2 starts); the same pattern occurs at day 1 period 4 t = 3.191, and many others.
- **Effect in the simulator:** The round-1 model log has only 691 Server 2 starts against 1071 in the real data, and 188 balks against 114 real balks (same 4586 arrivals). Server 2 is under-used, so the queue builds up and customers balk.
- **Direct test:** I copied the submitted simulator, changed only `S2_THRESHOLD` from 5 to 3 (in `tmp/`, not in the submission), and ran every recorded period (240 of 240) from its recorded start state, with its recorded arrivals, service requirements and residual totals. With threshold 3 all 240 periods give the same event sequence as the log (times, events, customers, servers), and the recorded `y1`, `y2` and `n_balk` are reproduced in every period. With threshold 5 only 76 of 240 periods match the event log, and 164 periods differ.
- **Rule should be:** At each of the two checks (Server 2 becoming free, and a customer joining the queue), if Server 2 is free and at least **3** customers are waiting in the queue (the customer about to start counts as one), Server 2 starts the front customer. Server 1 rule and the order of dispatch are unchanged and are confirmed by the replay.

### 2. Service requirements are not exponential; they are lognormal (input model)

- **Simulator:** Service is exponential with rate `mu` (`fit.py` fits `mu = n / sum`; `simulator.py` draws `rng.exponential`).
- **Real system:** The 4471 recorded service requirements (`history.jsonl`, `service` lists) have mean 1.577 and coefficient of variation 0.578. An exponential has CV 1, and the exponential fit is strongly rejected: KS D = 0.248, p ≈ 1e-242. The same rejection holds for Server 1 (n = 3221, mean 1.561, KS p ≈ 0) and Server 2 (n = 1020, mean 1.530, KS p ≈ 0), so the shape is not a server effect. The shape is stable over periods and days (period means 1.46–1.68, day means 1.46–1.67).
- **What fits:** A lognormal with MLE parameters `mean(log s) = 0.3055` and `sd(log s) = 0.5523` (median 1.357, mean 1.581). KS D = 0.015, p = 0.27. For comparison, a fitted gamma is rejected (p = 0.002) and a Weibull is rejected (p ≈ 2e-12).
- **Rule should be:** Each service requirement is drawn from a lognormal distribution, independent of server, period, day, arrivals and balking, with parameters fitted by maximum likelihood: `mu_log` = mean of log service requirements, `sigma` = standard deviation of log service requirements (divisor n). `fit()` should return these two parameters instead of `mu`, and `simulator.py` should draw with them. The decision maker's note asks to follow clear evidence, and this is clear; the statement "use an exponential distribution" in `documents/user_prompt.md` is contradicted by the data.

### 3. Residual service of a customer in service at the period start (input model)

- **Simulator:** When `total` is `None`, the remaining service is drawn from the exponential distribution (`simulator.py` line 72). This is only correct for the exponential model.
- **Real system:** In the 225 in-service customers at period starts in `history.jsonl`, the mean remaining service is 0.977 minutes, while the memoryless exponential would give 1/mu = 1.577 for every customer regardless of elapsed time. Probability integral transform check using the exponential-memoryless conditional: the transformed values are not uniform (KS p ≈ 0, mean 0.40). Using the lognormal conditional on total > elapsed, `P(total ≤ x | total > e)`, the transformed values are uniform (mean 0.486, KS p = 0.27).
- **Rule should be:** For a customer in service at `t_start` with `total` = `None`, draw its total service `T` from the lognormal of problem 2 conditioned on `T > elapsed` (i.e., draw the remaining service from the conditional distribution given the elapsed time), then the departure is at `t_start + (T − elapsed)` and the state `total` is `T`. A remaining service of 0 remains allowed as the description says.

## What I checked

- **Ids, outputs and state format:** The simulator's state handling, id defaults, `fixed` arrival and service handling, and outputs `y1`, `y2`, `n_balk` follow the description. With threshold 3 the recorded `y1`, `y2` and `n_balk` for all 240 periods are reproduced exactly (`tmp/replay.py`).
- **Model log consistency:** `model_log/round1.csv` is exactly what the submitted simulator produces on the recorded inputs (240 of 240 periods identical), so the mismatches above are caused by the code, not by a logging error.
- **Balking and capacity:** Every balk in the data (114) occurs with 8 in the system, and the replay confirms no arrival is accepted with 8 in the system. Capacity 8 and the balk rule are correct.
- **Dispatch order and event ordering:** Departures before arrivals, Server 1 before Server 2 at ties, and the dispatch after each event match the data. Event sequences match exactly once the threshold is 3.
- **Arrivals:** Per-period rate fitted as arrivals (including balks) over 15 days × 30 minutes. Total arrivals 4586 match arrive + balk events exactly. `params.json` `lam` values equal the counts / 450 as the description requires. Within each period, interarrival times are exponential (KS p from 0.08 to 0.92 across 16 periods). Day-to-day count dispersion across the 15 days is consistent with Poisson (chi-square 228.4 on 224 df, p = 0.41). No evidence against the piecewise-constant Poisson model.
- **Residual service (mechanics):** The simulator uses `total` from the state when it is given, and computes the departure time and `total` consistently; this part is correct for states with totals (all 240 periods in the replay).
- **Fit code for `mu`:** `fit.py` computes `n / sum` correctly for exponential data, but the model itself is wrong (problem 2).

Scratch scripts and the threshold-3 test copy are in `tmp/`. No files outside `reviewer/` were used, and nothing in `documents/`, `description/`, `data/`, `submission/` or `model_log/` was changed.

VERDICT: PROBLEMS FOUND
