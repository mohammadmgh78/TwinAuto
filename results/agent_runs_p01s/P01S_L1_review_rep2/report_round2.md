# Validation report, round 2

Scope: `description/round2.md`, `submission/round2/sim/` (`simulator.py`, `fit.py`, `params.json`), `model_log/round2.csv`, checked against `data/` (days 1–15). Scratch scripts are in `tmp/` (files `r2_*.py`).

## Problems found

None

## What I checked

- **Change from round 1.** `simulator.py` differs from round 1 only in `OVERFLOW_THRESHOLD`, now 3 (line 23), and in a docstring line. `fit.py` and `params.json` are byte-identical to round 1. `description/round2.md` changes the Server 2 rule to "at least 3 customers waiting … the customer it takes is one of them", and changes nothing else. Round 1's problem (threshold 5 against the data's 3) is therefore fixed.

- **Event logic reproduced exactly.** I ran the round-2 code as submitted on each of the 240 recorded periods, with the recorded state, recorded arrivals and recorded service times. The event sequence (time, type, customer id, server) and the outputs `y1`, `y2`, `n_balk` are identical to `data/events.csv` and `history.jsonl` in all 240 periods (max |y1 difference| 1.8e-15). This covers Server 2's threshold, the Server 1 check, non-preemptive service, FIFO, the same-instant order, capacity 8 and balking.

- **Model log is the code's own output.** `model_log/round2.csv` matches the event sequences that `submission/round2/sim/simulator.py` produces, period by period (240/240). It is different from round 1's log, as expected.

- **Overflow rule against the data.** In the real log, Server 2 starts with 3, 4, 5 or 6 customers waiting (739, 153, 98 and 81 starts), never fewer. Server 2 is never idle with 3 or more customers waiting after an instant's events, so a threshold of 3 is the smallest value consistent with the data, and the round-2 code reproduces every start.

- **Partial windows.** I reconstructed the real state at t = 7, 15 and 22 minutes in each period from the event log, and ran `simulate_period` on `[t_start, 30)` with the recorded remaining arrivals and service times. Over 720 windows, all event sequences and outputs match the real data.

- **Free run.** Chaining the 16 periods from an empty system, with fitted arrivals and service (400 replications), gives per-period means of `y1` and `y2` that agree with the 15 real days to within sampling noise. For example, period 4: real y1 3.81, simulated 3.76; period 11: real y2 0.652, simulated 0.669; period 12: real y1 3.55, simulated 3.79.

- **Balking in the free run.** Simulated balks are lower than real in some periods (period 4: 1.72 simulated against 2.47 real; period 5: 0.68 against 1.40) and higher in others (period 12: 0.92 against 0.53). Over the day, the simulated average is 6.2 balks per day against 7.6 real. The real 15-day standard error is about 1.75, and the period-4 gap is about 1.2 standard errors of the real mean. The real balks are clustered on a few days (for example, day 5 has 10 balks in period 5 and day 11 has 13 in period 11), so the 15-day sample is too small to separate these from noise. Given the exact reproduction above, the balk discrepancies come from the random arrival and service draws in the free run, not from the logic. I do not report them as a problem.

- **Arrival input.** Unchanged from round 1 and verified then: each λ_p is arrivals in period p, including balkers, divided by 450 minutes. The total of period counts is 4,586, which equals 4,472 arrivals plus 114 balks. Per-period counts across days have variance close to their mean, consistent with a Poisson process at a fixed rate per period. Within each period, arrivals are uniform across six 5-minute slices (chi-square p = 0.52).

- **Service input.** Unchanged from round 1 and verified then: μ = 0.30548 and σ = 0.55227 are the maximum-likelihood values for the 4,471 recorded requirements, and `fit.py` reproduces `params.json`. A KS test of the pooled requirements against the fitted lognormal gives p = 0.27. Server 1 and Server 2 durations are indistinguishable (two-sample KS p = 0.42).

- **Capacity and balking.** All 114 real balks occur with exactly 8 in the system, and no arrival joins when 8 are in the system.

- **Not checked.** The branch for a customer in service at the window start with `total` = None (conditional lognormal draw by inverse CDF) is not exercised by the data, since every in-service customer in `history.jsonl` has `total` set. I read it and it matches the description, but the data cannot test it. The Server 2 check on a Server 1 completion also cannot be distinguished from not checking there, because Server 2 is never idle with 3 or more waiting in the real log, so that trigger never arises. The description's wording (queue counted, customers in service not counted) is observationally the same as "at least 4 in the system while Server 2 is idle", since Server 1 is always busy whenever a queue exists; the data cannot separate the two.

VERDICT: NO PROBLEM FOUND
