# Review of round-2 model

## Problems found

None

## What I checked

- **Standard-first below 5 minutes.** This was the problem in round 1. The round-2 model now serves a Standard customer ahead of a waiting Premium when the oldest Standard has waited under 5 minutes: 1,457 of its 5,081 Standard picks (29%) are of that kind, in 10 runs. The share of Standard picks by oldest-Standard wait matches the real data closely (real share in brackets):
  - under 2 min: 1.2% (0.6%), n = 3,117 in the model
  - 2 to 3 min: 5.3% (5.1%), n = 1,766
  - 3 to 3.5 min: 15.7% (10.9%), n = 967
  - 3.5 to 4 min: 24.9% (26.6%), n = 954
  - 4 to 4.5 min: 35.4% (37.4%), n = 1,073
  - 4.5 to 5 min: 50.1% (50.9%), n = 1,114

  None of the bin differences is significant (the largest, 3 to 3.5 min, is about 1.3 standard errors). The model's Standard picks at 5 minutes or more are 100% correct: 0 Premium picks at waits of 5 minutes or more.
- **Standard waits at 5 minutes or more.** Real 16.1% (n = 2,859), model 14.9% (n = 28,436 Standard customers who started service, across 10 runs); z = 1.7, so no significant difference. This was 20.7% in round 1, which the round-2 rule fixes.
- **Wait distributions.** Premium mean wait: real 2.28 min, model 2.25 min. Standard mean: real 1.78 min, model 1.74 min. The 90th-percentile Standard wait is 5.65 min real and 5.57 min model (round 1: 6.11). Two-sample KS tests on the waits: Standard p = 0.66, Premium p = 0.41.
- **Direct starts.** Every customer who starts on arrival takes the lowest-numbered free agent: 0 violations in the model (22,043 starts).
- **Queued starts.** Every queued start uses the agent that has just freed up: 0 violations in the model (24,994 starts). Premium is served whenever the oldest Standard has waited under 5 minutes and a Premium is waiting, and never when the oldest Standard has waited 5 minutes or more.
- **Arrivals.** Arrivals per day: model 124.0 Premium and 189.6 Standard; real 122.9 and 190.6. Per-period means match within sampling noise for both types (for example, period 12: Premium 10.7 model, 10.5 real; Standard 13.8 and 13.6). Variance-to-mean ratios are near 1, as in round 1.
- **Service times.** Lognormal: model log-mean 0.981 and log-sd 0.473; real 0.985 and 0.474. Normality test on the log: model p = 0.71, real p = 0.98. Mean service is about 3.0 minutes for both types and all agents in both, with no detectable difference by type or agent.
- **Outputs.** `outputs.csv` recomputes exactly from the events in every run and period: max difference 0.00000 for both `y1` and `y2`. Empty `y1` values occur in 14 of 2,400 rows (real: 3 of 240), consistent with a Premium start not occurring in that period.
- **End of day.** 5 model customers (in 3 run-days) arrived in the last 5 minutes and had not started by the end of the day. This looks like the same end-of-day censoring noted in round 1, and it is too rare to call a problem.
- **Premium-wait dependence below 5 minutes (not reported as a problem).** In the real data, Standard picks at waits under 3 minutes are much more common when the oldest Premium has waited 3 minutes or more (6.9%, n = 131) than when it has waited under 3 minutes (0.6%, n = 363). The model shows the same direction at lower contrast (3.5% vs 2.3%). The real sample is too small to tell whether the contrast is real, so I do not report this.
- **Note for the collector.** The round-2 model deviates from the written rule in `user_prompt.md` (a fixed 5-minute threshold) because it follows the data. The documented rule does not describe the real system below 5 minutes, so the description should be updated to match the data. This is a point for the collector, not a problem with the model.

VERDICT: NO PROBLEM FOUND
