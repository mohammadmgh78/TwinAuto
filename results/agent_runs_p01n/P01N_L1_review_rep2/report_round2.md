## Problems found

None.

The one open point is a statistical watch item, not a demonstrated rule error, so I have not reported it as a problem. It is described under "What I checked".

## What I checked

- **Description vs round 1.** The round 2 description changes one rule: Server 2 starts when at least 3 customers are waiting (round 1 said 5). The round 2 code is identical to round 1 except `_S2_THRESHOLD = 3`. `fit.py` and `params.json` are unchanged from round 1 (same rates, mu = 0.30548, sigma = 0.55227).

- **Event logic (replay of all 240 recorded periods).** The round 2 code, run on the recorded state, arrivals and service times, reproduces the real event log for every period: same events, order, times (to 2e-6), customer ids and servers. It also reproduces y1, y2 and n_balk for every period. Script: `tmp/r2_check.py`. Because this replay uses the recorded inputs, it tests the logic, not the input models.

- **model_log/round2.csv.** Matches exactly what the submitted round 2 code produces on the recorded inputs (0 of 240 periods differ, 13,523 rows, same as `events.csv`). The log is a faithful record of the submitted code.

- **Free-running (random arrivals and service, recorded start states).** Mean Server 2 busy fraction and mean y1 agree with the real per-period averages to within about 0.03 and 0.2 in every period. Examples: period 11 y2 real 0.652, simulated 0.671; period 4 y2 real 0.585, simulated 0.618; period 0 y1 real 1.86, simulated 1.98.

- **Input models (unchanged from round 1, re-checked).** The history arrival lists equal the arrive + balk events. Rates equal arrivals ÷ (15 × 30). Inter-arrival gaps are consistent with exponential gaps. The lognormal fit holds (KS p = 0.27), Server 1 and Server 2 service distributions match, and the conditional remaining-service formula agrees with the 225 recorded in-service totals (KS p = 0.27 for the implied U values).

- **Watch item: balks in free-running mode.** With real arrivals and random service, the simulated total of balks over all 16 periods and 15 days is 91.7 on average (sd 9.9), against 114 real. The one-sided probability of at least 114 is about 0.013. Per-period, periods 4 and 5 show the same gap (real 37 and 21 over the 15 days, simulated 23.9 and 13.0 on average, with probabilities of about 0.02 each). Period 11 is also low but within chance (P = 0.20).
  - The balk logic itself is not the cause. With the real service times the replay is exact.
  - The service distribution is not the cause either. Resampling the real service times from their own empirical pool gives 89 balks on average (P = 0.007), so the marginal shape is not enough to explain the gap.
  - I found no day effect (ANOVA across days p = 0.87), no serial correlation in service times (lag-1 autocorrelation 0.009), and no balk relation to mean service (Spearman p = 0.53).
  - So the real sequence of events produces more balks than random draws from the model would, and I cannot tie that to a rule or an input. With one realised sample of 15 days, I cannot rule out chance, and I have not shown a problem.
  - To settle it, the collector could look for a hidden driver of balking, such as a within-period arrival pattern that the period-level Poisson rates do not capture. Adding more days of data would also help.

VERDICT: NO PROBLEM FOUND
