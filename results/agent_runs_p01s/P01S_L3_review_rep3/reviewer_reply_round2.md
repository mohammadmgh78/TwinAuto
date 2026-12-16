I wrote `reports/round2.md`. I found no problems in round 2.

The three round-1 corrections are in place: capacity 8, Server 2 starts with 3 or more waiting, and Server 2 takes the head of the queue. The round-2 simulator reproduces the real event log in all 240 periods (same events, balk counts and y2, and y1 where it can be checked). `model_log/round2.csv` matches the real log exactly.

I also checked the parts round 1 did not exercise:
- Splitting a period into [0, 15) and [15, 30) gives the same result as running it whole.
- Simulated arrival counts match the fitted rates, and arrival timing looks Poisson within each period.
- Service times do not depend on congestion, and residual service draws follow the conditional lognormal.
- With simulated inputs, the 15-day balk total is 89.5 on average against 114 real. This is z = 1.46, so I did not report it as a problem. The simulated y2 total matches (57.5 against 55.6).

Two limits. The y1 check covers only the 66 periods with no pre-period departures, because the logs do not record those customers' arrival times. The residual-service check is a separate test, not a full replay with simulated inputs.

VERDICT: NO PROBLEM FOUND