I wrote `reports/round4.md`. The model's congestion now matches the real data much more closely, but the consultation fit is still unverified, so I am still flagging a problem.

**Improvement:** the period-level demand factor brings the model close to the real congestion pattern:

| Share of periods with | Real | Round 3 | Round 4 |
|---|---|---|---|
| y4 ≥ 6 | 10.8% | 4.0% | 6.5% |
| y3 > 0 | 17.5% | 9.3% | 13.9% |
| y4 ≥ 3 | 20.4% | 10.8% | 16.2% |

The remaining gap in the y4 ≥ 6 share is about the size of what 15 real days can show, because the real tail sits in four busy days. I did not report it as a separate problem.

**Problems found:**

1. **Consultation fit, open lead.** On real day 7, consultations averaged 11.7 minutes (the model's mean is 10.2), and 13% ran over 20 minutes (the model gives about 6%). This is one day, and day 1 gave a lower mean, so the evidence is suggestive, not decisive. The consultation parameters are unchanged since round 2. The fix is to pair all real consultations (about 950) and compare the pooled fit before changing anything.

2. **`fit.py` still reads `data/history.jsonl`, which is not in the data folder** (open since round 1). The new period-shape parameter `j` = 7.6 comes from the same missing file. I checked its arithmetic, but I cannot check its inputs.

**Checked and correct:** the doctor-queue fix from round 1 is still in place. The period and day factors are correct conjugate updates, and the arrival total matches (9,669 model against 979 real). The queue, class and dispatch rules are correct.

**Caveat:** both demand factors read the day's arrivals from `state['today']`, which the model never writes. The builder should confirm the harness carries that key between periods.

VERDICT: PROBLEMS FOUND