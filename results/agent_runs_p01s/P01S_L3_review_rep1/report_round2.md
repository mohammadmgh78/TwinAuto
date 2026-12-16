# Review of round 2

## Problems found

None.

## What I checked

- **Round 1 corrections are in the code.** `CAPACITY = 8`, `S2_THRESHOLD = 3`, and Server 2 takes `queue.pop(0)` (head of the queue). The description now says the same. The rules match what I found in round 1 (`reports/round1.md`).

- **Exact replay of the real log.** I ran the builder's `simulate_period` on each of the 240 recorded periods, with the recorded initial state, recorded arrivals and recorded service requirements in start order.
  - Every event (time to 1e-6, event type, customer id and server) matches `data/events.csv` in all 240 periods. An initial 3-decimal comparison gave 238/240, but both differences are rounding of times to 3 decimals, not differences in the events.
  - The event log matches `model_log/round2.csv` in the same 238/240 (3-decimal) sense. The log is a faithful record of the submitted code.
  - Recomputed outputs match the history: y1 maximum error 2e-15, y2 maximum error 0, and `n_balk` equal in all periods.

- **Split-window handoff.** For each period I ran `[0, 15)`, passed the returned `state` into a second call with `t_start = 15` and the remaining service list, and compared the combined events with a full-period run. They match in 240/240 periods, so the state format and the `ids` handling work across windows.

- **Edge cases, run directly on the simulator.**
  - Four waiting with both servers idle at `t_start`: Server 1 takes the head, and Server 2 is started at once with the next customer (three still waiting). Correct.
  - Three waiting with both servers idle: only Server 1 starts; Server 2 stays idle. Correct.
  - Eight in the system (two in service, six waiting) with arrivals: both arrivals balk. Correct.
  - Empty system with no arrivals: `y1` is NaN and `n_balk` is 0. Correct.
  - Window `[0, 1)`: only events in the window are recorded, and `y2` and the returned state are consistent with a customer still in service at `t_stop`.

- **Input models.**
  - `fit(data)` reproduces `params.json` exactly. The arrival rates are `(arrivals including balks) / (450 min)` per period. The lognormal parameters are μ = 0.30548 and σ = 0.55227 (population standard deviation).
  - `fit()` runs on a different folder (a 20-line copy of `history.jsonl`) and returns a valid dictionary.

- **Free simulation from recorded states** (`simulate_period` with `fixed = None`, 400 replications per period, starting from each recorded state). Mean y1 and y2 per period agree with the real period averages (for example, y2 for period 11 is 0.664 simulated against 0.652 real; y1 for period 4 is 3.82 against 3.81). Balks are discussed below.

- **Balks in free simulation.** Over the 15 days the simulated total is 91.9 balks (sd 18.6, 5–95% range 63 to 128), against 114 real. The real total is inside the simulated range (P(sim ≥ 114) ≈ 0.12). Per-period differences such as period 5 (0.74 simulated, 1.40 real per day) are within sampling noise for 15 days. I do not report a problem on this basis.

- **Observation, not a problem.** Within-period inter-arrival gaps, rescaled by the period rate, have mean 0.95 and CV 1.00, with a KS test against Exp(1) giving p = 0.009. This is a weak signal of some departure from homogeneous Poisson arrivals within periods. It does not show up in the balk totals or in y1 or y2, so I do not treat it as a defect of round 2. The collector may want to keep it in mind if later rounds show balk or y2 errors.

VERDICT: NO PROBLEM FOUND
