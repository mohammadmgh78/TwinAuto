I wrote `reports/round2.md` with the verdict below. The round-1 threshold problem is fixed, and I found no new problem.

- **Logic:** Replaying all 240 periods with the round-2 simulator from the recorded start state reproduces the real event log exactly, with the same events, times, ids and servers. The outputs y1, y2 and n_balk also match in every period. The builder's own `model_log/round2.csv` matches the real log in every period too.
- **Split periods:** Running each period in two halves gives the same events as a whole-period run.
- **Stochastic check:** Mean Server 2 busy fraction (0.240 against 0.2315 real) and mean time in system (2.93 against 2.92) match the data. The simulated balk total is 90 against 114 real. That gap is about 1.4 SD of the replication spread, so I recorded it as a watch item rather than a problem.
- **Inputs:** `fit.py` and `params.json` are unchanged from round 1 and still match the data.
- **Not checked:** The order of Server 1 and Server 2 starts at the same instant, because the data contain no such case.

VERDICT: NO PROBLEM FOUND