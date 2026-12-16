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
| all simulated | y1 | 0.019 | 0.050 | 1.000 | 0.49 |
| all simulated | y2 | 0.200 | 0.043 | 0.003 | 0.30 |
| all simulated | y3 | 0.020 | 0.053 | 1.000 | 0.50 |
| all simulated | y4 | 0.017 | 0.052 | 1.000 | 0.49 |
| arrivals sim, service hist | y1 | 0.025 | 0.039 | 0.794 | 0.51 |
| arrivals sim, service hist | y2 | 0.019 | 0.040 | 0.467 | 0.50 |
| arrivals sim, service hist | y3 | 0.028 | 0.039 | 0.620 | 0.50 |
| arrivals sim, service hist | y4 | 0.020 | 0.041 | 1.000 | 0.51 |
| arrivals hist, service sim | y1 | 0.011 | 0.048 | 1.000 | 0.49 |
| arrivals hist, service sim | y2 | 0.232 | 0.036 | 0.003 | 0.27 |
| arrivals hist, service sim | y3 | 0.012 | 0.050 | 1.000 | 0.51 |
| arrivals hist, service sim | y4 | 0.025 | 0.048 | 1.000 | 0.47 |

Mean PIT: about 0.5 if the model is right; above 0.5, the model underpredicts that output; below 0.5, it overpredicts.

**Importance scores** (shares, sum to 1; read with the W values):

| Output | Arrivals | Service | Logic |
|---|---|---|---|
| y1 | 0.02 | 0.17 | 0.82 |
| y2 | 0.02 | 0.98 | 0.00 |
| y3 | 0.19 | 0.03 | 0.78 |
| y4 | 0.02 | 0.00 | 0.98 |
