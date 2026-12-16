# Validation report, round 1

## Problems found

### 1. Server 2 start threshold is 3 waiting customers, not 5

- **Simulator (round 1):** Server 2 starts a customer only if at least 5 customers are waiting at the test moment, counting the customer who has just joined. This is the rule in `description/round1.md`, "Server rules", and in `documents/user_prompt.md`.
- **Real system:** Server 2 starts when at least **3** customers are waiting at the test moment, again counting the customer who has just joined (and after Server 1 has taken its customer at that instant, as the description says).
- **Evidence:**
  - In the real log (`data/events.csv`), all 1071 Server 2 starts happen with exactly 3 to 6 waiting customers. None happens with 0, 1 or 2 waiting.
  - 517 of the Server 2 starts are triggered by an arrival that brings the queue to exactly 3 waiting. Example: day 1, period 3, t = 3.419411. Customer 4 joins, the queue is customers 2, 3, 4 (3 waiting), Server 2 is idle, and the log shows `start, 2, server 2` at that instant. Under the round-1 rule this does not start.
  - The other 554 are triggered by a Server 2 departure, with 3 to 6 waiting.
  - Replaying the real event log (all 240 periods, 13,523 events, with its own arrivals, service times and starting states) under each candidate threshold: threshold 1 and 2 differ from the log in 235 and 205 periods; threshold 3 matches in all 240 periods; threshold 5 (the round-1 value) differs in 164 periods.
  - The round-1 simulator with recorded inputs (the same test as `model_log/round1.csv`) starts 691 customers at Server 2. The real system starts 1071. It balks 188 customers; the real system balks 114.
  - Example of the divergence: day 1, period 3, t = 3.419 (above). The real system starts customer 2 on Server 2; the round-1 simulator leaves customer 2 waiting until Server 1 frees at t = 3.852.
- **Rule should be:** Server 2 starts a customer when, at a test moment, the number waiting (including a customer who has just joined, and after Server 1 has taken its customer at that instant) is **at least 3**. The test moments stay as the description has them: when Server 2 becomes free, and when a customer joins the queue. It is not tested when Server 1 takes a customer.

### 2. Server 2 takes the customer at the front of the queue, not the back

- **Simulator (round 1):** When Server 2 starts, it takes the most recent joiner (the back of the queue).
- **Real system:** Server 2 takes the customer who has waited longest (the front of the queue), the same customer Server 1 would take next. All 1071 Server 2 starts in the log take the front customer. Server 1 starts are also all from the front (3400 of 3400).
- **Evidence:**
  - Replay of the real log with the round-1 threshold (5) and the back-of-queue pick differs from the log in 164 periods. With threshold 3 and the front-of-queue pick, the replay matches all 240 periods exactly, so this change is needed together with change 1.
  - Scratch test (in `tmp/`, not the builder's submission): a copy of the round-1 simulator with only the two changes above, run with recorded arrivals, service times and starting states, reproduces the real event log in all 240 periods (same events, same order, times within 1e-5). Its period outputs match the recorded ones: max difference in y1 about 3e-7, in y2 about 2e-8, and total balks 114 = 114.
  - The unchanged round-1 simulator under the same recorded inputs differs from the log in 164 periods (y1 differs by up to 3.7 minutes in a period, y2 by up to 0.30).
- **Rule should be:** When Server 2 starts, it takes the customer at the **front** of the queue (the one who has waited longest), the same customer that Server 1 takes. Server 1 keeps the same front-of-queue rule.

**Note for the collector:** Both points contradict `documents/user_prompt.md` (threshold 5, back of queue). The decision maker's note says to follow the data where they clearly contradict the documents, and to record this under that note in `conversation.md` with this evidence.

## What I checked

- **Event logic against the real log.** Replaying the real event log with the description's rules and with the two corrected Server 2 rules, using the recorded arrivals, service times and starting states:
  - Server 1 is first-in-first-out: all 3400 Server 1 starts take the front of the queue. Round 1 does this correctly.
  - The capacity limit of 8 (queue plus both servers) and balking: with the corrected rules, the balk events match the log exactly. Round 1 implements the limit correctly.
  - Order of processing at the same instant: departures before arrivals, Server 1 before Server 2 on ties, Server 1 rule before the Server 2 test. With the corrected rules the event order matches the log exactly. Round 1 implements this order correctly.
  - Server 2 is tested only when it becomes free and when a customer joins. No Server 2 start in the log happens at a Server 1 start. Round 1 implements this correctly.
  - Service is non-preemptive and runs to completion. Round 1 is correct on this.
- **Initial state and in-service customers.** Round 1 uses the recorded starting state (`state` in history) with recorded remaining service: the event logs match on the 240 periods when the Server 2 rule is corrected (see above), so the handling of customers in service at `t_start` is correct.
- **Conditional draw for customers in service with no given total.** Round 1 draws T from the lognormal conditioned on T > e by inversion, as the description requires. Empirical CDFs of 20,000 draws match the theoretical conditional CDF at e = 0, 0.5 and 1.5 (differences under 0.005), and every draw is greater than e. Correct.
- **Arrival model.** Poisson with a piecewise-constant rate per period (16 periods, same every day). Round 1 fits the rate as arrivals (including balkers) per period over all days divided by 15 × 30 minutes; `params.json` matches these values.
  - Day-to-day counts per period are consistent with a Poisson process with a common rate (dispersion test p-values from 0.096 to 0.975).
  - Interarrival times within each period are consistent with exponential at the fitted rate (KS p-values from 0.06 to 0.99).
  - Arrivals within each 30-minute period are consistent with uniform placement (KS p-values from 0.08 to 0.99).
  - No evidence of a day trend or of arrivals depending on state. The model is correct.
- **Service model.** Lognormal, one distribution for both servers, the same in every period. Round 1 fits mu and sigma as the mean and the ddof=0 standard deviation of the log of all 4471 recorded requirements: mu = 0.3055 and sigma = 0.5523 (confirmed independently). Checks:
  - KS test of all recorded requirements against the fitted lognormal: p = 0.27. Log values have skew −0.09 and excess kurtosis −0.10.
  - Server 1 and Server 2 durations (from the log, 3221 and 1020 services): per-server lognormal fits have KS p = 0.78 and 0.20; a two-sample KS test between the servers has p = 0.43. Using one distribution for both servers is supported.
  - Mean log requirement varies by period from 0.27 to 0.38. I did not test whether this is more than noise, so I am not reporting it as a problem.
- **Simulator outputs.** y1 (mean sojourn of customers who depart in the window), y2 (fraction of the window Server 2 is busy) and n_balk are computed over [t_start, t_stop) as the description requires. Verified by the replay above, with the two Server 2 corrections.
- **Fit and interface.** `fit.py` uses only the arrival and service fields of `history.jsonl`, as the description requires. It reads the data folder given as an argument and does not read `data/` at call time in the simulator. Interface details (`simulate_period` signature, return values and `record=True` output) are consistent with `interface.md`.

VERDICT: PROBLEMS FOUND
