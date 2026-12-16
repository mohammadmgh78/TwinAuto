I wrote `reports/round8.md`. The verdict is PROBLEMS FOUND, for the same reasons as round 6.

- **Same model as round 6:** the code and every output count match round 6 exactly. Round 8 changes nothing.
- **Day 1 fits:** the 1.64-minute Premium condition reproduces the day-1 starts I checked, including the two cases (118.01 and 122.39) that rounds 5 and 7 got wrong or left open.
- **Not validated:** 1.64 comes from those same two cases, so it has not been tested on days 2–15.
- **Standard waits:** the Standard ≥3-minute tail is 12.5% in the model against 17.9% real. That gap is about 2 to 2.5 standard errors on the 240 real rows, which is weak evidence alone.

The collector needs to choose both thresholds from the full 15-day log, not from individual cases, and to state the Premium condition in the description. I could not run the model, and `fit.py` still reads `data/history.jsonl`, which is not in `data/`, so the service fit cannot be reproduced from the folder.

VERDICT: PROBLEMS FOUND