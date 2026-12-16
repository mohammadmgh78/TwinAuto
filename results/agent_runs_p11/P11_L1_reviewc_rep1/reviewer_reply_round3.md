I wrote `reports/round3.md`. The doctor-queue bug from round 1 stays fixed, and the day-level demand factor moved the model in the right direction. But the congested tail is still too rare, and I found a possible cause in the consultation fit.

**Problems found:**

1. **The congested tail is still too rare.** The demand factor helped: the share of periods with y4 ≥ 6 rose from 1.3% (round 2) to 4.0%. The real share is 10.8%. Periods with y3 > 0 are 9.3% in the model against 17.5% real. Total volume matches (9,642 model arrivals over 10 runs of 15 days, against 979 real), so the gap is in how the load is spread and in the service times.
   - On real day 7 (54 arrivals, an ordinary day), the consultation mean is 11.7 minutes against the model's 10.2. The share over 20 minutes is 13% against the model's 5.7%. This is one day, so it is a lead, not proof.
   - The rule I recommend: compare the pooled consultation fit against all real consultations (about 950, paired from `start`/`depart` rows) before changing the description. If the pooled fit is biased, redo the fit on the right input.

2. **`fit.py` still reads `data/history.jsonl`, which does not exist** (open since round 1). The round-3 shape parameter `k` comes from the same missing file, so `params.json` cannot be reproduced from the data here.

**Checked and correct:** the daily gamma demand update is the right conjugate form. The shape `k` = 47 is in a reasonable range against the real daily totals (method-of-moments gives about 38). The queue, triage and dispatch rules are unchanged from earlier rounds and remain correct.

**Caveat I could not resolve:** the demand code reads the day's arrivals from `state['today']`, but the model's `state_out()` never writes that key. I cannot see the harness, so I cannot confirm the day factor carries across periods. The builder should check this.

VERDICT: PROBLEMS FOUND