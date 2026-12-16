# Validation report, round 1

Scope: `description/round1.md`, `submission/round1/sim/` (`simulator.py`, `fit.py`, `params.json`), `model_log/round1.csv`, checked against `data/` (15 days, 240 periods). Scratch scripts are in `tmp/`.

Method: (a) tabulated balks, queue lengths at Server 2 starts and Server 1 starts from `data/events.csv`; (b) fitted candidate service distributions to the 4471 recorded service values; (c) reran the builder's `simulate_period` on every recorded period with the recorded state, arrivals and service values (`tmp/compare_outputs.py`); (d) wrote a small diagnostic replay in `tmp/replay_alt.py` (not the builder's code) to test candidate rules against the recorded outputs.

## Problems found

### 1. Capacity: the real queue holds 6 waiting customers, not 6 in the system

- **Simulator (and description):** a customer balks when 6 customers are in the system (`CAPACITY = 6` in `_arrive`, counting the customers in service).
- **Real system:** a customer balks when **6 customers are waiting** in the queue. Both servers are then busy, so the system holds 8.
- **Evidence:**
  - All 114 balk events in `events.csv` occur with exactly 6 waiting, both servers busy, 8 in the system (`tmp/check_real2.py`). None occurs with fewer.
  - Joining arrivals never see more than 5 waiting (max 5 before the join, 7 in the system before the join; `joins` table). So a 6-waiting queue is the real limit.
  - Recorded period-start states reach 6 waiting and 8 in the system (e.g. day 1, period 11 starts with 2 waiting and 2 in service; the maximum queue at a period start is 6).
  - Builder's rerun on recorded inputs: 486 balks against 114 recorded; the periods' balk counts differ in 99 of 240 periods (`tmp/compare_round1.csv`). Example: day 1 period 4 has 4 recorded balks. At 3.82 min the real log shows 7 in the system, which the simulator's rule forbids.
- **Rule should be:** an arrival balks if 6 customers are already waiting in the queue (at the arrival instant). It joins otherwise. In the data, the system therefore holds at most 2 + 6 = 8 customers. The description's "at most 6 in the system" should be replaced.

### 2. Server 2 threshold: Server 2 starts when at least 3 customers are waiting, not 5

- **Simulator (and description):** Server 2 starts the queue front only when at least 5 customers are waiting (`R2_THRESHOLD = 5`).
- **Real system:** Server 2 starts as soon as **3 customers are waiting**, counting the customer that starts.
- **Evidence:**
  - Queue length at the moment of each of the 1071 recorded Server 2 starts (queue including the starter): 3 → 739 starts, 4 → 153, 5 → 98, 6 → 81. No Server 2 start has fewer than 3 waiting.
  - Server 2 is never idle at an R2 trigger (a Server 2 departure or a join) with 3 or more waiting. The triggers with Server 2 idle show only 1 or 2 waiting (1067 and 1115 cases).
  - Replay of all 240 recorded periods with the recorded inputs (`tmp/replay_alt.py`): threshold 3 reproduces the recorded `n_balk`, `y2` and `y1` in **all 240 periods**. Threshold 4 mismatches 22 periods on `n_balk` and about 160 on `y2`. Threshold 5 mismatches 37 periods on `n_balk` and about 164 on `y2`.
  - Recorded Server 2 starts: 1071. Builder's rerun: 464.
- Note: whenever Server 2 is idle with a non-empty queue, Server 1 must be busy (R1 would have taken the customer), so "at least 3 waiting" is the same as "at least 4 in the system" in every state. The data cannot tell these two readings apart, and either gives the same behaviour.
- **Rule should be:** when Server 2 is idle and the number waiting (including a customer that has just joined) is at least 3, Server 2 starts the front customer. The checks happen at the same times as in the description (Server 2 freed, and a join).

### 3. Service times are not exponential

- **Simulator (and description):** service requirements are exponential with one rate `mu` for both servers (`params.json`: `mu = 0.6343`, mean 1.577).
- **Real system:** the service requirements are not exponential.
- **Evidence** (4471 recorded service values, all periods and days):
  - Coefficient of variation 0.578. An exponential has CV 1.
  - Kolmogorov–Smirnov distance from the fitted exponential: 0.248 (essentially zero p-value). The 10%, 50%, 90% and 99% quantiles are 0.66, 1.38, 2.74 and 4.55, against 0.17, 1.09, 3.63 and 7.26 for the exponential.
  - Candidate fits (MLE, same data): lognormal with `mu_log = 0.3055`, `sigma = 0.5523`, mean 1.58, KS 0.015. Gamma with shape 3.50, scale 0.451, KS 0.027. The lognormal fits best of those tried. Weibull (KS 0.056) and Erlang-3 (KS 0.040) are worse.
  - Servers look alike: Server 1 mean 1.56 (CV 0.57, n = 3221), Server 2 mean 1.53 (CV 0.60, n = 1020). No evidence of a difference between the servers, and the mean does not vary much by period (1.51 to 1.70).
- **Rule should be:** service requirements are drawn from a single non-exponential distribution, the same for both servers and all periods (for example lognormal with the fitted parameters above, or a gamma with shape about 3.5). `fit.py` should estimate that distribution from `history.jsonl`. Remaining service of a customer in service with `total = None` should be drawn from the same distribution conditional on exceeding the elapsed time, since the memoryless property no longer holds.
- Caveat: the replay used the recorded service values, so it does not test the fitted distribution. I did not run a full simulation with the lognormal, so the parameters are a recommendation supported by goodness-of-fit, not a validated model.

## What I checked

- **Arrival input model:** `fit.py` implements `lambda_p = (arrivals in period p over all days, including balks) / (30 × days)`. `params.json` matches it exactly (4586 arrivals in total). Per-period count dispersion is around 1 (0.4 to 1.5 across 15 days), consistent with the Poisson assumption at this sample size. The Poisson arrival model is accepted, and only the rates are changed by the fit.
- **Server 1 rule (R1):** in the recorded log, Server 1 is never idle with a non-empty queue after an instant is complete (0 cases). The code checks R1 on Server 1 departure and on each join, as described. Accepted.
- **Balk and join bookkeeping:** the code's balk, join and capacity logic runs as written. The 486 balks in the builder's log match the builder's own rule with `CAPACITY = 6`, so the log is consistent with the code. The defect is in the rule, not the implementation.
- **Initial states:** no recorded period-start state has an idle Server 1 with a queue, or an idle Server 2 with 3 or more waiting. So "no server rule at `t_start`" does not conflict with the data.
- **Output definitions:** the replay uses the description's definitions (`y1` from arrival times, including customers already in the system at `t_start`; `y2` from busy time clipped to the window). With the corrected rules (problems 1 and 2) it matches all 240 recorded `y1`, `y2` and `n_balk` values exactly. So the output definitions are correct.
- **Fixed-input mechanics in `simulate_period`:** the code uses the recorded arrivals and service values in order, numbers arrivals from the list position, and uses `total` for customers in service. The builder's rerun ran without errors on all 240 periods and produced `events` and `state` as required.
- **Not checked:** the order of simultaneous events (departures before arrivals at the same instant). Exact ties are rare in continuous times, and I did not test them separately. The `fit.py` interface and the behaviour on a folder other than `data/` were not exercised.

VERDICT: PROBLEMS FOUND
