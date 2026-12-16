# Validation report, round 1

## Problems found

### 1. Server 2 dispatch threshold is 3, not 5

- **Simulator (round 1):** Server 2 starts the front customer only if at least 5 customers are waiting, checked after step 1 (`simulator.py`, `SERVER2_MIN_QUEUE = 5`, `_dispatch`).
- **Real system:** Server 2 starts a customer as soon as at least **3** customers are waiting (counted after Server 1's step 1, the starting customer included). It never starts with 1 or 2 waiting.
- **Evidence:**
  - Reconstructing the queue from `data/events.csv` and the period start states in `history.jsonl`, the queue length at the 1,000+ real Server 2 starts is 3 (739 times), 4 (153), 5 (98) and 6 (81). No Server 2 start ever happens with a queue of 1 or 2. The minimum is 3 in all 16 periods.
  - After every time group of events, Server 2 is idle with a queue of 0, 1 or 2 in all cases. There is never a time when Server 2 is idle with 3 or more waiting, which is what the rule would produce with a threshold of 3.
  - Example, day 1, period 3, t = 3.419411: customer 4 arrives. Server 1 holds customer 1, and customers 2, 3, 4 are waiting. Server 2 is idle and starts customer 2 at once (real log). The round-1 log leaves Server 2 idle here and only starts customer 2 on Server 1 at t = 3.851585.
  - Example, day 1, period 3, t = 5.320308: customer 2 departs Server 2 while customers 6, 7, 8 are waiting. The real log starts customer 6 on Server 2 at once.
  - Replay test: I ran the round-1 `simulate_period` on all 240 real periods, with the recorded starting state, arrivals and service times, and compared the event lists in order. With the threshold at 5, 164 of 240 periods differ from the real log. With the threshold at 3, all 240 periods match exactly (same times, events, customer ids and servers). Balks in the round-1 log are 188 against 114 real, on the same arrivals.
  - The document `documents/user_prompt.md` says 5, but the data contradict it. The decision maker's note says to follow the evidence.
- **Rule should be:** When Server 2 is idle, and after step 1 the queue holds at least **3** waiting customers, the front customer starts service at Server 2. Equivalently, with the queue length counted before this customer leaves, the condition is `len(queue) >= 3`. Everything else in the dispatch rule (step 1, applied first; the rule after departures and after joining arrivals; non-preemptive service) is consistent with the data.

### 2. Service requirements are not exponential

- **Simulator (round 1):** service requirements are exponential with one rate μ = 0.6343 per minute (`fit.py`, `params.json`). The remaining service of a customer in service is drawn from the same exponential, with no memory of the elapsed time.
- **Real system:** service requirements are less variable than exponential.
  - n = 4471 service requirements in `history.jsonl`, mean 1.577 min, standard deviation 0.911, **CV = 0.578** (an exponential has CV = 1).
  - A KS test against the fitted exponential gives p ≈ 1.5 × 10⁻²⁴², so the exponential is clearly rejected.
  - Lognormal, fitted by maximum likelihood (mean of log x = 0.3055, sd of log x = 0.5523), has a KS p-value of 0.27 and fits well. Its mean is 1.581. Gamma (shape ≈ 3.5) is rejected at p = 0.002, and Weibull is rejected at p ≈ 10⁻¹².
  - The shape is the same for both servers (events-matched sample: Server 1 mean 1.561, Server 2 mean 1.530, two-sample KS p = 0.43) and does not depend on the queue length at the start of service (means 1.54 to 1.57 across queue-length bins). So one shared distribution is right; only its family is wrong.
- **Rule should be:** service requirements are drawn from a lognormal with log-mean 0.3055 and log-sd 0.5523 (the same for both servers and all periods), fitted by maximum likelihood from the history service values. For a customer in service at `t_start` with total `None`, the remaining service should be drawn from the same lognormal **conditional on exceeding the elapsed time e** (the remaining time is not memoryless). Exponential-based memorylessness does not hold for this distribution.
- **Note on scope:** the round-1 log is run with the recorded service times fixed, so the remaining-service rule is not exercised by `model_log/round1.csv`. The problem with the remaining-time rule follows from the service family being wrong; the evidence for it is the service shape above.

## What I checked

- **Event logic in the simulator:** with the Server 2 threshold set to 3, the round-1 simulator reproduces every real event (time, event, customer id, server, in order) for all 240 periods, from the recorded state, arrivals and service times. So the rest of the logic is right: Server 1 dispatch, non-preemptive service, event order at equal times (departures, Server 1 before Server 2, then arrivals in order), dispatch after departures and after joining arrivals, and the starting-state handling (elapsed time, ids −1, −2, …, −100, −101).
- **Capacity and balking:** every real arrival that joins sees fewer than 8 in the system (counts 0 to 7); every balk happens with exactly 8 in the system (114 balks). The rule "balk at 8, no return, balks still take an arrival id" is correct.
- **Arrival input model:** λ_p = arrivals in period p / (15 × 30) matches the recorded counts (e.g. period 0: 7.93 arrivals per day, λ = 0.264). Counts per period across the 15 days are consistent with Poisson: the dispersion statistic is 228.4 on 224 df (p = 0.41). Pooled over all periods, the arrivals in the first, second, … 5-minute block of each period are about equal (730 to 801 per block), so there is no visible trend within a period. This check is weak (it does not separate the 16 rates), so I rely on the per-period count test. The arrival model is consistent with the data.
- **Service input model, server split and queue dependence:** see problem 2. The mean is fitted correctly by μ = n / Σx (the fit formula is right for an exponential; the family is the problem).
- **Output definitions:** `y1`, `y2` and `n_balk` are computed over the window as described, and the round-1 replay has the same event sequence as the real log once problem 1 is corrected, so the outputs computed from the events agree with the real outputs.

VERDICT: PROBLEMS FOUND
