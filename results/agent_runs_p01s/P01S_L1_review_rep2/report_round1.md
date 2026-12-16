# Validation report, round 1

Scope: `description/round1.md`, `submission/round1/sim/` (`simulator.py`, `fit.py`, `params.json`), `model_log/round1.csv`, checked against `data/` (days 1–15). Scratch scripts are in `tmp/`.

## Problems found

### 1. Server 2 overflow threshold is 3 waiting, not 5

**What the simulator does.** `simulator.py` line 23 sets `OVERFLOW_THRESHOLD = 5`, and `_check` (line 160) starts a customer on Server 2 only when `len(self.queue) >= 5`. The description (Logic, "Server 2 (overflow)") says the same: "at least 5 customers are waiting in the queue". `documents/user_prompt.md` also says 5.

**What the real system does.** Server 2 starts when at least **3** customers are waiting, counting the customer it takes.

Evidence from `data/events.csv`, rebuilt event by event with the initial state from `history.jsonl`:

- Server 2 starts in the data: 1,071. Queue length just before each start (the customer taken is included): 3 → 739 starts, 4 → 153, 5 → 98, 6 → 81. **None occurs with fewer than 3 waiting.** Of the starts, 892 (83%) happen with exactly 3 or 4 waiting, which a threshold of 5 would not allow.
- Instants at which Server 2 is idle after all events at that instant, with no start: queue length 0 → 2,574 instants, 1 → 1,665, 2 → 1,115. **Never 3 or more.** So the data show the threshold is exactly 3.
- Example: day 1, period 3, t = 3.419411. Customer 4 arrives while Server 1 is busy and two customers are already waiting, so 3 are waiting. Server 2 starts customer 2 at that instant. The simulator does not start Server 2 there, and its event sequence diverges from this point.

**Effect of the error.** I ran the builder's own simulator code on every recorded period, starting from the recorded state with the recorded arrivals and service times:

- As submitted (threshold 5): event sequence identical to the real log in **76 of 240** periods, and `y1`, `y2`, `n_balk` identical in the same 76. Other periods differ at the first Server 2 start with 3 or 4 waiting.
- Same code with the threshold changed to 3 (done in memory in my script, file unchanged): event sequence and `y1`, `y2`, `n_balk` identical to the real data in **240 of 240** periods (max |y1 difference| 1.8e-15).

A free run (16 periods chained from an empty system, 400 replications, fitted inputs) confirms the effect over the day:

| period | real y1 | sim y1 (threshold 5) | sim y1 (threshold 3) | real y2 | sim y2 (threshold 5) | sim y2 (threshold 3) |
|---|---|---|---|---|---|---|
| 4 | 3.81 | 5.32 | 3.76 | 0.585 | 0.533 | 0.612 |
| 11 | 3.91 | 5.33 | 3.92 | 0.652 | 0.573 | 0.669 |
| 12 | 3.55 | 5.45 | 3.79 | 0.519 | 0.461 | 0.543 |
| 2 | 2.62 | 3.49 | 2.74 | 0.117 | 0.054 | 0.145 |

With threshold 5, Server 2 is too rarely used, so waits are too long (`y1` too high) and Server 2's busy fraction is too low. With threshold 3 the free-run averages agree with the 15 real days to within sampling noise.

**The rule should be:** when Server 2 is idle and at least **3** customers are waiting in the queue, it starts the customer at the front of the queue. The check is made on the same triggers as now (Server 2's own completion, and each queue join after the Server 1 check). Customers in service are not counted. Given that Server 1 is always busy whenever a queue exists (see "What I checked"), this is observationally the same as "at least 4 in the system while Server 2 is idle", so the data cannot tell these two wordings apart. The queue-based wording reproduces all 240 periods.

## What I checked

- **Event logic reproduced exactly.** With the threshold at 3, the builder's code reproduces every recorded event (time, type, customer id, server) in all 240 periods, and the outputs `y1`, `y2`, `n_balk`. This covers Server 1 (starts whenever idle and queue non-empty; it was never idle with a queue in the data), non-preemptive service, the same-instant order (completions S1 then S2 before arrivals; S1 check before S2 check on a join), and FIFO.
- **Model log is the code's own output.** `model_log/round1.csv` matches the event sequences produced by `submission/round1/sim/simulator.py` exactly (0 differing periods), so the log is genuine output of this code. It differs from the real log only by the threshold problem above.
- **Output definitions.** Recomputing `y1` (mean arrival-to-departure time of departures in the period, with pre-period arrivals taken from the state), `y2` (fraction of the period with Server 2 busy, including service already in progress at the start), and `n_balk` from `events.csv` reproduces `history.jsonl` (max difference 4e-7, from CSV rounding) and gives 0 balk mismatches. The description's definitions are right.
- **Capacity 8 and balking.** All 114 balks occur with exactly 8 in the system. No arrival joined when 8 were in the system (arrivals joining see at most 7). The maximum in system is 8. Balkers are counted as arrivals.
- **Partial windows.** I reconstructed the real state at t = 7, 15 and 22 minutes in each period from the event log (elapsed and total service for customers in service, customer ids, queue arrival times) and ran `simulate_period` on `[t_start, 30)` with the recorded remaining arrivals and service times. Over 720 windows (240 periods × 3 cut points) the event sequences and outputs match the real data with the threshold at 3.
- **Arrival input.** Each λ_p equals arrivals in period p (including balkers) divided by 450 minutes (15 days × 30). The total of the period counts is 4,586, which equals 4,472 arrivals plus 114 balks. Day-to-day counts per period have variance close to their mean, which is consistent with a Poisson process with a fixed rate per period. Within each period the arrivals are uniform across six 5-minute slices (chi-square p = 0.52), so there is no evidence of a rate that changes inside a period.
- **Service input.** The fitted μ = 0.30548 and σ = 0.55227 are the maximum-likelihood values for the 4,471 recorded requirements, as `fit.py` computes them, and match `params.json`. A Kolmogorov–Smirnov test of the pooled requirements against the fitted lognormal gives p = 0.27. Server 1 and Server 2 service durations do not differ (two-sample KS p = 0.42), which supports the description's single shared distribution. Log-service skewness (−0.09) and excess kurtosis (−0.10) are small. The Shapiro–Wilk test on log-service is marginal (p = 0.04), which I do not regard as evidence of a problem given the small skew and kurtosis.
- **Pooled interarrival test.** Interarrival times normalised by the period rate give a KS p of 0.009 (D = 0.024). That is borderline, the within-period uniformity above does not support it, and I do not report it as a problem.
- **Free run (after the threshold fix).** Per-period means of `y1`, `y2` and balks over 400 replications agree with the 15 real days within sampling noise (see the table in problem 1).

**Not checked.** The branch for a customer in service at the window start with `total` = None (conditional lognormal draw, inverse-CDF method) is not exercised by the data: every in-service customer in `history.jsonl` has `total` set. I read the code and it matches the description (U uniform on (F(e), 1), S = F⁻¹(U), with F the lognormal CDF), but the data cannot test it. The Server 2 check on a Server 1 completion is also not distinguishable in the data: Server 2 was never idle with 3 or more waiting, so that trigger never arises in the real log.

VERDICT: PROBLEMS FOUND
