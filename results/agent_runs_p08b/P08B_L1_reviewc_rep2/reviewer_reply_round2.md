I wrote `reports/round2.md`. The round-1 agent bug is fixed, but the model still does not reproduce the real system, mainly because it assumes constant arrival rates through the day.

**Fixed:** each call now frees its agent, and the round-2 model serves about 336 calls per day against 324 in the real log. Each call departs once, and the period-boundary artifacts are gone.

**Problem:** the real call arrivals vary strongly by period. Over the 15 real days, the 30-minute periods range from 187 calls (period 0) to 458 (period 11), against a constant average of about 320. The model uses one rate per class for the whole day, so it misses the peaks. The effect shows in the balks:
- Standard callers balk 2.6% of the time in the model against 8.4% in the real log.
- The real balks cluster in the high-arrival periods (periods 4–5 and 10–12) and the model's are nearly absent.
- The model leaves about 0.55 callers per day unserved at the end of the day; the real log leaves about 0.07 per day.

The rule the collector should write: one Poisson rate per class for each 30-minute period, estimated as calls in that period over 15 days divided by 450 minutes, where calls are `arrive` plus `balk` rows. The documents say the rate is the same all day, and this evidence contradicts that. I counted the periods by total calls, not by class, so the collector should compute the split by class before fitting.

**Checked and correct:** the balk thresholds (8 Premium, 5 Standard), the priority rules and agent order, the overall arrival rates and the service-time mean.

**Not verified:** `fit.py` still reads `data/history.jsonl`, which is not in `data/`, so the service parameters cannot be reproduced from the folder. I also could not run the model, so the constant-rate versus time-varying-rate explanation is inferred from the logs rather than tested.

VERDICT: PROBLEMS FOUND