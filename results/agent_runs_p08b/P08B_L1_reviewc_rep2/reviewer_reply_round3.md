I wrote `reports/round3.md`. Round 3 fixes the arrival-rate problem from round 2, but the priority rule still does not match the real system.

**Fixed and matching:**
- Per-period arrival rates reproduce the real call counts in each period.
- Total balks are close to the real log: Standard 7.8% against 8.4%.
- Balks peak in the same periods as the real log.
- Starts are 326 per day against 324 in the real log.

**Problem:** the real system gives Standard callers priority at about 2 minutes of waiting, not the 5 minutes the documents and the model use. Four real starts on day 1 break the 5-minute rule. For example, at 125.25 Standard 71 is served after waiting 2.19 minutes while Premium 70 has waited 4.5 minutes. The model's Standard waits of 5 minutes or more appear in 109 of 2,400 period rows, against 1 of 240 in the real log. The collector should estimate the threshold from all 15 days; my bracket of 1.5–2.2 minutes comes from day 1 alone.

**Not verified:** I could not run the model. `fit.py` still reads `data/history.jsonl`, which is not in `data/`, so the service-time fit cannot be reproduced from the folder.

VERDICT: PROBLEMS FOUND