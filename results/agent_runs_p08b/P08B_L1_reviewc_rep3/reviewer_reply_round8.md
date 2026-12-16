I wrote `reports/round8.md`. The Premium override at 8 minutes now matches the real cases I checked. The remaining problem is the split of long waits between the two classes.

**Problems found**
1. **Standard waits are too short and Premium waits too long.** For waits of 3 minutes or more, the real data has 32 Premium rows and 43 Standard rows out of 240 periods. The model has 427 Premium and 178 Standard rows out of 2,400, which scales to about 43 and 18 per 240. The 2.1-minute Standard rule seems to cut Standard waits short, but the six real decisions in the day-1 window favour a low threshold. So I cannot say from reading alone whether the cause is the Standard threshold, the Premium override, or a service-time mismatch. The report asks the collector to re-derive the rules from all of `data/events.csv`.

**What checks out:** the Premium override at 8 minutes matches the real cases I checked. Starts, departures, arrivals, balk rates and output completeness are all consistent with the data.

**Still open:** `fit.py` still reads `history.jsonl`, which is not in `data/`, so the lognormal `mu` and `sigma` remain unverified.

**Note:** `reports/` has reports only for rounds 1–4, and `model_results/` has no folders for rounds 5–7. I reviewed round 8 on its own and did not compare it with those rounds.

VERDICT: PROBLEMS FOUND