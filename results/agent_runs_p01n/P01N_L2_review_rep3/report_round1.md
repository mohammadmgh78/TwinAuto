# Validation report, round 1

## Problems found

### 1. Server 2 starts at 3 waiting customers, not 5

**Simulator (round 1):** `S2_MIN_WAITING = 5`. Server 2 starts a customer only if at least 5 customers are waiting when it is idle and a check happens (Server 2 departure, or an arrival that joins the queue).

**Real system:** Server 2 starts when at least **3** customers are waiting (not counting the customer in service). Evidence from replaying `data/events.csv`, tracking the waiting count after the Server 1 rule at every check moment when Server 2 was idle (`tmp/s2_check.py`):

| Check moment | Waiting after Server 1 rule | Server 2 started |
|---|---|---|
| arrival joins, Server 2 idle | 0, 1, 2 | never (851, 883, 827 cases) |
| arrival joins, Server 2 idle | 3 | always (517 of 517) |
| Server 2 departs, Server 2 idle | 0, 1, 2 | never (45, 184, 288 cases) |
| Server 2 departs, Server 2 idle | 3, 4, 5, 6 | always (222, 153, 98, 81) |

Server 2 made 1071 starts in the real log. Of these, 892 happened with exactly 3 or 4 waiting, which the round-1 rule would never allow. There is no case in the real log of a start with 2 or fewer waiting.

Example: day 1, period 3, t = 3.419411. Customer 4 arrives while Server 1 serves customer 1. Customers 2, 3 and 4 are then waiting. Server 2 starts customer 2 at the same instant (`events.csv`, rows for day 1 period 3). The round-1 simulator does not start it there, so its event sequence diverges at that point. Another example: day 1 period 3, t = 5.320308. Server 2 finishes customer 2, three customers (6, 7, 8) are waiting, and Server 2 starts customer 6.

**Effect in the round-1 simulator:** replaying all 240 recorded periods with the recorded arrivals and service times (`tmp/replay.py`), only 76 of 240 periods give the same event sequence as the real log. The round-1 model log has 4255 starts against 4471 real, and 188 balks against 114 real. Free-running the round-1 simulator from the recorded start states over 100 replications per day gives 212 balks in total against 114 real, and a mean Server 2 busy fraction of 0.161 against 0.232 real.

**Rule that matches the data:** Server 2 starts a customer when it is idle and at least **3 customers are waiting** in the queue (customers in service are not counted). The check moments stay the same. Equivalently, 4 or more customers are in the system while Server 1 is busy. I changed only this constant in a scratch copy (`tmp/variant3`), and with it all 240 recorded periods reproduce the real event sequence exactly (same event order, same ties), with y1 and y2 matching the history to about 2e-15.

### 2. Service times are not exponential

**Simulator (round 1):** exponential service with μ = 0.63428 per minute, as the description requires. The MLE is correct for that family (4471 requirements, mean 1.5766 min).

**Real system:** the service requirements (`service` fields of `history.jsonl`) are clearly not exponential:
- Coefficient of variation 0.58. An exponential has CV 1.
- KS test against the exponential with the same mean: D = 0.248, p ≈ 1e-242.
- Quantiles, real vs exponential with the same mean: median 1.38 vs 1.09; 90% 2.74 vs 3.63; 99% 4.55 vs 7.26.
- A lognormal fits well: log-scale μ = 0.3055, σ = 0.5523 (mean 1.581). KS D = 0.015, p = 0.27. A gamma fits less well (shape 3.5, p = 0.002).
- Service does not depend on the server (mean 1.56 for Server 1, 1.53 for Server 2) or much on the period (period means 1.49 to 1.68), so one distribution for all is supported.
- The `service` requirements match the event-log durations (start to depart) to within 1e-6.

**Rule that the data support:** service requirements are lognormal, with the parameters above, the same for both servers and all periods. For a customer already in service at the start of a window, its remaining time should be drawn from the lognormal conditioned on exceeding its elapsed time, not from Exp(μ). The description currently asks for exponential fitting, which is what the decision maker's note allows only where the data do not contradict it.

**Effect on balks is not clear-cut:** with the threshold fixed and exponential service, a free run gives 130 balks in total (real 114). With lognormal service it gives 91. Both are within the noise of 15 days, so balk totals do not decide between them. The rejection of the exponential shape itself is strong. I am not claiming a specific balk or waiting-time error from it.

## What I checked

- **Capacity of 8.** In the real log, balks occur only when the system holds 8 customers (114 balks, all at n = 8). Arrivals are admitted only when n ≤ 7 (no admission at n = 8). The round-1 model log has the same pattern.
- **Server 1 rule.** Server 1 starts a waiting customer whenever it is idle, both on arrival and on its own departure. The replays with the threshold fixed match the real log in every period, including the ties.
- **Event order at equal times.** Departures before arrivals, Server 1's departure before Server 2's, and the start after the departure in the log: all match in the 240 replayed periods with the threshold fixed.
- **Outputs y1, y2, n_balk.** With recorded arrivals and service, the threshold-3 variant reproduces y1 and y2 for every period to about 2e-15, and n_balk exactly.
- **Window splitting.** Simulating [0, 15) and then [15, 30) from the returned state, with the remaining service list, gives the same events as one whole-period run, in all 240 periods (round-1 code and the threshold-3 variant).
- **Round-1 model log.** `model_log/round1.csv` is exactly what the round-1 code produces when replayed with the recorded inputs.
- **Arrival model in fit.py.** Arrival counts per period, including balkers, equal the number of `arrivals` in history (0 mismatches). The rates are counts / (15 days × 30 min). The parameters in `params.json` match this. Within-period interarrival times are consistent with exponential at the period rates (time-rescaled KS p = 0.009; marginal, not reported as a problem). Counts per period show roughly Poisson variance.
- **Initial state handling.** Customers in service at the start of a period are given their recorded `total`, and their remaining time is computed from it correctly in the replays.

Scratch files are in `tmp/` (`cmp1.py`, `s2_check.py`, `replay.py`, `inputs.py`, `inputs2.py`, `freerun.py`, `split.py`, and the variants `tmp/variant3`, `tmp/variant4`). No file outside `reviewer/` was touched, and nothing under `documents/`, `description/`, `data/`, `submission/` or `model_log/` was changed.

VERDICT: PROBLEMS FOUND
