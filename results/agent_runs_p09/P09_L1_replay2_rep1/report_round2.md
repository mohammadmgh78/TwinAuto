## Validation results (round2)

Data: days 1–15.

### Part 1. Logic: step replay

Every instant with a real event was replayed: the simulator was started in the recorded state just before it, with the recorded inputs, and run to the next recorded event. Steps: 7759; steps with a mismatch: 0.

| Component | Decisions checked | Mismatches |
|---|---|---|
| C1 start or wait | 4548 | 0 |
| C2 which customer | 3885 | 0 |
| C3 which agent | 3885 | 0 |
| timing | 7759 (steps checked) | 0 |
| state bookkeeping | 7759 (steps checked) | 0 |

C1 is a decision whenever someone is waiting (callers who arrive at that instant included) and an agent is free (agents who finish a call at that instant included). C2 and C3 count the starts. Timing and bookkeeping are checked only in steps where every decision matched.

### Part 2. Input models: subtrace-conditional

Test: univariate W1. Data: days 1–15, 240 periods. Runs per period and configuration: 50. p-values: calibrated null from 20 refits of fit.py; Holm-adjusted across the tested configurations for each output.

W measures how far the PIT values are from uniform. Compare it with "95% if correct", the value W stays below 95% of the time when the model is right.

| Configuration | Output | W | 95% if correct | p-value (Holm) | Mean PIT |
|---|---|---|---|---|---|
| all simulated | y1 | 0.019 | 0.039 | 0.975 | 0.49 |
| all simulated | y2 | 0.011 | 0.041 | 1.000 | 0.51 |
| all simulated | y3 | 0.017 | 0.041 | 1.000 | 0.50 |
| all simulated | y4 | 0.017 | 0.039 | 1.000 | 0.49 |
| arrivals sim, service hist | y1 | 0.026 | 0.046 | 0.830 | 0.49 |
| arrivals sim, service hist | y2 | 0.011 | 0.039 | 1.000 | 0.49 |
| arrivals sim, service hist | y3 | 0.028 | 0.046 | 0.731 | 0.49 |
| arrivals sim, service hist | y4 | 0.016 | 0.052 | 1.000 | 0.50 |
| arrivals hist, service sim | y1 | 0.018 | 0.041 | 0.975 | 0.48 |
| arrivals hist, service sim | y2 | 0.020 | 0.038 | 1.000 | 0.52 |
| arrivals hist, service sim | y3 | 0.018 | 0.039 | 1.000 | 0.52 |
| arrivals hist, service sim | y4 | 0.017 | 0.042 | 1.000 | 0.48 |

Mean PIT: about 0.5 if the model is right; above 0.5, the model underpredicts that output; below 0.5, it overpredicts.

**Importance scores** (shares, sum to 1; read with the W values):

| Output | Arrivals | Service | Logic |
|---|---|---|---|
| y1 | 0.18 | 0.05 | 0.77 |
| y2 | 0.08 | 0.00 | 0.92 |
| y3 | 0.00 | 0.13 | 0.87 |
| y4 | 0.10 | 0.00 | 0.89 |
### Part 3. Input streams, checked directly

Each recorded input stream is compared with what the model itself generates for it: the model was run 20 times from every recorded state with all inputs simulated. Arrivals: the number of calls per period of the day, recorded against the model (Poisson test). Service: the requirements of the calls each agent starts, recorded against the model (two-sample Kolmogorov-Smirnov). p-values are Holm-adjusted across all streams. The logic does not enter this part, so it can be read even when Part 1 shows mismatches.

**Arrivals:** 16 periods, 0 rejected.

| Service stream | Recorded calls | Model calls | Mean (recorded / model) | Median | 90th percentile | KS D | p-value (Holm) |
|---|---|---|---|---|---|---|---|
| service, agent 1 | 1824 | 36271 | 3.036 / 3.033 | 2.664 / 2.701 | 4.995 / 5.017 | 0.0168 | 1.000 |
| service, agent 2 | 1550 | 31709 | 3.025 / 3.033 | 2.74 / 2.707 | 5.02 / 5.019 | 0.0191 | 1.000 |
| service, agent 3 | 511 | 10207 | 6.088 / 6.027 | 5.41 / 5.391 | 10.243 / 9.907 | 0.0231 | 1.000 |

