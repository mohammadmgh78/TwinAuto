# Review of round 2

## Problems found

None

## What I checked

- **Round-1 problems are fixed.** `description/round2.md` and `submission/round2/sim/simulator.py` now use the rules the data show: Server 2 starts when it is free and at least 3 customers are waiting (`SERVER2_THRESHOLD = 3`, line 15), and it takes the head of the queue (`queue.popleft()`, line 193). The Server 1 rule, the trigger moments for Server 2, and the processing order are unchanged and match the data.
- **Replay of recorded periods.** I replayed all 240 recorded periods through the round-2 simulator, from each recorded starting state with the recorded arrivals and service times. y1, y2 and `n_balk` match the recording in 240 of 240 periods (max |error| 0). The start and depart events match in all 240 periods.
- **Model log.** `model_log/round2.csv` has the same 13,523 rows as `data/events.csv`: the same events, customer ids and times (max time difference 0). Its Server 2 starts all take the head of the queue with 3, 4, 5 or 6 waiting; there are no Server 2 starts with fewer than 3 waiting.
- **Recorded data.** Re-checking the data with the threshold and pick rule as written: no Server 2 start with 0–2 waiting, and no Server 2 idle state with 3 or more waiting after any arrival or Server 2 departure. Server 1 always took the head of the queue. Balks occur only with 8 in the system.
- **Partial windows and handover.** Each recorded period was run as two windows, [0, 15) and [15, 30), with the state at minute 15 handed over (`record=True`). The events, the balk counts and the time-weighted y2 match the full-period replay in all 240 periods. This covers the `t_start`/`t_stop` interface and the output `state` format, which round 1 did not test.
- **Residual service draw.** For elapsed service e = 0, 0.5, 1.0 and 2.5, 20,000 draws of T given T > e were checked against the lognormal CDF: the transformed values are uniform (KS p = 0.14 to 0.33), so the inverse-CDF draw is correct. The recorded data still do not exercise this path, since every in-service state carries `total`.
- **Input models.** `fit.py` is unchanged from round 1, and `params.json` is identical to round 1's: the per-period rates (arrivals / (30 min × 15 days)) and the lognormal fit (mu = 0.30548, sigma = 0.55227). The round-1 checks still hold: service KS p = 0.27 pooled, Server 1 and Server 2 durations not distinguishable (p = 0.43), and arrival times uniform within each period (KS p = 0.09 over all periods).
- **Free-run balks.** Simulating each recorded period from its recorded state with random arrivals and service gives an expected total of about 89 balks over the 15 days (sd 17), against 114 recorded (P(≥114) ≈ 0.08). As in round 1, this is not significant, so I do not report it as a problem.

VERDICT: NO PROBLEM FOUND
