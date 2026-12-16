## Problems found

None

## What I checked

**Round-1 corrections are implemented.** Compared with round 1, the round-2 `simulator.py` changes only these lines: `CAPACITY` 7 → 8, `OVERFLOW_THRESHOLD` 5 → 3, and Server 2 takes `popleft()` (head) instead of `pop()` (tail). `fit.py` and `params.json` are unchanged from round 1 and still reproduce from `data/history.jsonl` (service μ, σ and the 16 arrival rates match `fit()` exactly).

**Replay of the real log (fixed inputs).** For all 240 recorded periods, I ran the round-2 simulator from the recorded start state, with the recorded arrival times and service requirements. Customers in service at the period start use their real remaining time, which I took from the real depart times. Results:
- The event sequence (time, event, customer, server) matches `events.csv` in every period, with times within 2e-6 (the log is rounded to 6 decimals). This covers ordering at equal times, the Server 1 and Server 2 rules, and balks.
- The balk count matches `n_balk` in every period (114 in total).
- y2 matches the recorded y2 in every period.
- y1 matches the recorded y1 in the periods where no customer present at the period start departs in the period (the arrival time of such a customer is not recorded). I did not check y1 in the other periods.

**`model_log/round2.csv`.** It is identical to `events.csv` in all 240 periods (exact match, 13,523 rows, 4472 arrive, 4471 start, 4466 depart, 114 balk). So the round-2 log is consistent with the real system on the recorded inputs.

**Window logic (`t_start`, `t_stop`).** Running a period as [0, 15) and then [15, 30), with the state passed from the first window to the second, reproduces the whole-period run in every period: same events, same balk total, and the time-weighted y2 of the two windows equals the whole-period y2.

**Simulated inputs.**
- *Arrivals:* with simulated arrivals, the mean arrival count for period 11 over 40,000 runs is 34.26 against 30·λ = 34.27 (se 0.03). For the window [15, 30) the count matches 15·λ in periods 0, 4 and 11. Within-period arrival times are consistent with a constant rate: for busy periods 4, 5, 10, 11 and 12, the offsets are uniform in 30 minutes (KS p between 0.09 and 0.73), and the inter-arrival coefficient of variation is 0.99, as for an exponential distribution.
- *Service:* the service time does not depend on congestion. Mean service is 1.55 to 1.59 for every number in system at the start (1 to 7), and the lognormal fit is consistent with the pooled data (KS p = 0.27 in round 1; unchanged here).
- *Residual service:* for customers already in service, the drawn total is always above the elapsed time, and the draws follow the lognormal conditioned on exceeding the elapsed time (KS p from 0.18 to 0.999 for elapsed 0, 0.3, 1.0 and 3.0).
- *Whole-period output against the data, simulated inputs (300 runs per period, starting from recorded states):* the simulated y2 total is 57.5 against 55.6 real. The simulated balk total over the 15 days is 89.5 on average (sd 16.7) against 114 real, z = 1.46, and 9% of simulated runs reach 114 or more. This gap is within normal variation, so I do not report it as a problem. The per-period balk counts are small, so the 15-day total is the only usable check here.
- *Mean y1 with simulated inputs:* on the 66 periods where y1 can be checked (see above), the simulated mean y1 is 2.333 against 2.323 real.

**Points not covered.** The check of simulated runs starting from recorded states used the real remaining service time for customers already in service, so it tests the arrival and service draws, not the residual draw itself (that is covered by the separate conditional-draw check above). A check of y1 over periods with pre-period departures needs the real arrival times of those customers, which the logs do not record, so it was not done.

VERDICT: NO PROBLEM FOUND
