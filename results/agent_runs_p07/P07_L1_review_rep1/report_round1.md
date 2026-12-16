# Review of round-1 model

## Problems found

### 1. Standard customers are served ahead of waiting Premium customers before 5 minutes

**What the model does.** When an agent frees up and a Premium customer is waiting, the model serves the oldest-waiting Standard customer only if that customer has waited at least 5 minutes. Otherwise it serves the oldest-waiting Premium customer. In the 10 runs, all 4,913 Standard picks made while a Premium was waiting had an oldest-Standard wait of at least 5.0 minutes, and no Standard customer was served ahead of a waiting Premium below 5 minutes.

**What the real system does.** The real system follows the 5-minute rule when the oldest Standard customer has waited 5 minutes or more: all 422 such decisions were Standard picks, and no Premium was picked in that case. Below 5 minutes, the real system often serves Standard first. Of the 913 real decisions with a Premium waiting and an oldest Standard wait under 5 minutes, 143 (15.7%) served the Standard customer. The share rises steeply with the oldest Standard's wait:

| Oldest Standard wait (min) | Decisions | Share served Standard |
|---|---|---|
| under 2 | 316 | 0.6% |
| 2 to 3 | 178 | 5.1% |
| 3 to 3.5 | 110 | 10.9% |
| 3.5 to 4 | 94 | 26.6% |
| 4 to 4.5 | 107 | 37.4% |
| 4.5 to 5 | 108 | 50.9% |

Examples from the real log, day 1:
- At 63.08 min (period 2), Standard customer 27 started service after waiting 3.75 min, while Premium customer 30 had been waiting 1.99 min.
- At 138.81 min (period 4), Standard customer 89 started service after waiting 4.77 min, while Premium customer 87 had been waiting 7.10 min.

The model's wait distribution differs from the real one as a consequence:
- Standard customers who wait 5 minutes or more: real 16.1% (n = 2,859), model 20.7% (n = 28,377); z = −5.8.
- Standard 90th-percentile wait: real 5.65 min, model 6.11 min (two-sample KS test on Standard waits: p < 0.001).
- Premium waits agree closely: mean 2.28 min real and 2.24 min model; 90th percentile 6.74 and 6.70 min.

**What the rule should be.** The 5-minute rule holds at 5 minutes and above, and the real data contradict the model below 5 minutes. Below 5 minutes, Standard customers are served ahead of waiting Premium customers with a probability that rises with the oldest Standard's wait (table above). I could not find a deterministic rule that reproduces this:
- The best single threshold on the oldest Standard's wait is about 4.8 minutes, and it still misclassifies 135 of 913 decisions (15%). Per-day best thresholds range from 3.3 to 5.0 minutes, and none is exact.
- No linear separator in the oldest Standard's wait, the oldest Premium's wait, queue lengths, period, agent, the service time of the job that just finished, or the time since the last arrival separates the two outcomes.

So the collector should not describe the rule as a fixed 5-minute threshold. The model should reproduce the observed rule below 5 minutes, which is a probabilistic Standard-first choice rising with the oldest Standard's wait. The mechanism behind that probability is not identified here, and the collector or decision maker should supply it.

## What I checked

- **Event structure.** Real: 4,702 arrivals, 4,702 starts, 4,688 departures; the 14 customers still in service at the end of a day have starts with no departures. Model: all arrivals start except 9 customers who arrived in the last 5 minutes of a day (3 run-days, one with 6). This looks like end-of-day censoring. The real log has none, but 9 in 150 run-days is too few to call a difference.
- **Direct starts.** In every case where a customer started on arrival, the lowest-numbered free agent was used: 0 violations in the real data (2,175 starts) and 0 in the model (21,529 starts).
- **Queued starts use the freed agent.** Every queued start coincides with a departure from the same agent: 0 violations in the real data (2,527 starts) and in the model (25,217 starts).
- **Premium priority and Standard priority at 5 minutes and above.** The model shows 0 violations of its documented rule. The real data are consistent with Standard-first at 5 minutes and above, and with Premium-first when the oldest Standard has waited under 5 minutes in 770 of 913 decisions (the exceptions are Problem 1).
- **Arrivals.** Arrival counts by period and type in the model match the real data within sampling noise (for example, period 12: Premium 10.5 real, 10.8 model; Standard 13.6 real, 13.6 model). Variance-to-mean ratios by period are near 1 in both, so Poisson arrivals with per-period rates are consistent with the data.
- **Service times.** Real and model service times are both lognormal. Log-service mean and standard deviation: real 0.985 and 0.474, model 0.985 and 0.473. Normality test on the log: real p = 0.97, model p = 0.86. Mean service is about 3.0 minutes for both types and all agents, with no detectable difference by type or agent.
- **Outputs.** `outputs.csv` matches the event files exactly in both the real data and the model: every `y1` and `y2` value recomputes from the events to within rounding. Empty `y1` values occur where no Premium starts in a period, in both the real data (3 of 240) and the model (20 of 2,400).
- **Per-period waits.** The real outputs (15 days) are too noisy to compare period by period, so I compared the full wait distributions from the event logs instead. Overall means agree closely, except the Standard difference described in Problem 1.

VERDICT: PROBLEMS FOUND
