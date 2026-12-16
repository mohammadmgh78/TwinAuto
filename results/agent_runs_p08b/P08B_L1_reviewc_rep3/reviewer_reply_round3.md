I wrote `reports/round3.md`. The per-period arrival rates and the balk rates now match the data, but the Premium priority rule still lets Premium waits grow too long.

**What round 3 fixes**
- **Arrival shape:** the per-period rates sum to the real calls per class, and run 1 reproduces the real call counts in periods 0, 4 and 11 (206, 439 and 458, against 187, 453 and 458 summed over 15 days).
- **Balking:** Standard balks are 7.8% of calls (real 8.4%), and Premium balks are 0.13% (real 0.2%).

**Problems found**
1. **Premium waits are too long, because there is no Premium override.** In 7 of the 2,400 model rows, the mean Premium wait is 8 minutes or more (up to 9.47). The real data never reaches 8 minutes; its largest is 7.86. The report recommends a Premium override at about 8 minutes, ahead of the Standard rule.
2. **Still open:** `fit.py` reads `history.jsonl`, which is not in `data/`. So the per-period rates cannot be regenerated from the folder, and the lognormal `mu` and `sigma` are still unverified. The per-period rates do agree with the data totals I checked.

VERDICT: PROBLEMS FOUND