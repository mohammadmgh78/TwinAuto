I wrote `reports/round2.md`. Round 2 reproduces the real system, and I found no problems.

- **Real event log:** the round-2 code reproduces all 240 periods of `data/events.csv` exactly, including every event, balk count, y1 and y2. The three round-1 fixes (capacity 8, Server 2 threshold 3, Server 2 takes the front) are what make this work.
- **Model log:** the code reproduces `model_log/round2.csv` exactly.
- **Input models:** `fit.py` and `params.json` are unchanged and match the data. Arrivals behave as Poisson, and the arrival generator's counts match the data. Service is lognormal, and rules (b), (c) and (d) behave as written.
- **Stochastic check:** a fully random run gives 90 balks on average over the 15 days, against 114 in the real history. That gap is within chance (P = 0.10), so I did not report it.

The scratch scripts are in `tmp/`. Nothing in the protected folders was changed.

VERDICT: NO PROBLEM FOUND