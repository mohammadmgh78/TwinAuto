I wrote `reports/round1.md`. The round-1 simulator has one logic error: the Standard patience threshold should depend on how many Standard customers are waiting.

**Problem found:** The simulator takes the earliest Standard customer only after a fixed 5 minutes of waiting. In the real system the threshold is 5 − 0.5 × n_S, where n_S is the number of Standard customers waiting, counting that customer.

- **Evidence:** Of 1,091 departures with both types waiting, the fixed rule gets 257 wrong, all by taking a Standard customer that had waited less than 5 minutes. Split by n_S, the Standard and Premium choices separate cleanly at thresholds 4.5, 4.0, 3.5, 3.0 and 2.5 for n_S = 1 to 5. A queue-length threshold fits much worse (867 of 1,091).
- **Effect:** As submitted, 65 of the 240 recorded periods replay with a different event log, and the same 65 give different y1/y2. In a scratch copy with only this rule changed, all 240 periods reproduce the real event log and outputs. I did not modify the submission.
- **Open point:** The data do not pin down the threshold for n_S of 6 or more. The report asks the collector to state it.

**Checked and found correct:** the lowest-idle-agent rule on arrival (2,338 starts, no violations), the order of events at equal times, Premium-first and earliest-customer choice in the other rules, the lognormal service fit (KS p = 0.97), and the remaining-service draw for customers already in service. The arrival rate fit follows the description, but 15 days are too few to test Poisson behaviour firmly.

Scratch scripts are in `tmp/`. I did not touch the protected folders.

VERDICT: PROBLEMS FOUND