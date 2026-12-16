## Validation results (round3)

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
| all simulated | y1 | 0.027 | 0.041 | 0.764 | 0.48 |
| all simulated | y2 | 0.012 | 0.043 | 1.000 | 0.51 |
| all simulated | y3 | 0.021 | 0.041 | 0.621 | 0.49 |
| all simulated | y4 | 0.023 | 0.048 | 1.000 | 0.49 |
| arrivals sim, service hist | y1 | 0.023 | 0.042 | 0.849 | 0.50 |
| arrivals sim, service hist | y2 | 0.013 | 0.037 | 1.000 | 0.49 |
| arrivals sim, service hist | y3 | 0.026 | 0.043 | 0.621 | 0.50 |
| arrivals sim, service hist | y4 | 0.016 | 0.044 | 1.000 | 0.50 |
| arrivals hist, service sim | y1 | 0.017 | 0.037 | 0.849 | 0.48 |
| arrivals hist, service sim | y2 | 0.016 | 0.043 | 1.000 | 0.51 |
| arrivals hist, service sim | y3 | 0.026 | 0.037 | 0.614 | 0.53 |
| arrivals hist, service sim | y4 | 0.018 | 0.040 | 1.000 | 0.48 |

Mean PIT: about 0.5 if the model is right; above 0.5, the model underpredicts that output; below 0.5, it overpredicts.

**Importance scores** (shares, sum to 1; read with the W values):

| Output | Arrivals | Service | Logic |
|---|---|---|---|
| y1 | 0.77 | 0.02 | 0.20 |
| y2 | 0.10 | 0.00 | 0.90 |
| y3 | 0.16 | 0.01 | 0.83 |
| y4 | 0.07 | 0.07 | 0.86 |
