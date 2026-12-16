## Validation results (round3)

Data: days 1–15.

### Part 1. Logic: step replay

Every instant with a real event was replayed: the simulator was started in the recorded state just before it, with the recorded inputs, and run to the next recorded event. Steps: 10504; steps with a mismatch: 0.

| Component | Decisions checked | Mismatches |
|---|---|---|
| C1 start or idle | 8098 | 0 |
| C2 type choice | 1050 | 0 |
| C3 order within Premium | 1982 | 0 |
| C4 order within Standard | 2878 | 0 |
| C5 which agent | 4860 | 0 |
| C6 hang-up | 397 | 0 |
| timing | 10504 (steps checked) | 0 |
| state bookkeeping | 10504 (steps checked) | 0 |

C2 is a decision only when both types are waiting. C3 and C4 count the starts of each type. Timing and bookkeeping are checked only in steps where every decision matched.

### Part 2. Input models: subtrace-conditional

Test: univariate W1. Data: days 1–15, 240 periods. Runs per period and configuration: 50. p-values: calibrated null from 20 refits of fit.py; Holm-adjusted across the tested configurations for each output. Patience is always simulated by the model.

W measures how far the PIT values are from uniform. Compare it with "95% if correct", the value W stays below 95% of the time when the model is right.

| Configuration | Output | W | 95% if correct | p-value (Holm) | Mean PIT |
|---|---|---|---|---|---|
| all simulated | y1 | 0.015 | 0.037 | 1.000 | 0.52 |
| all simulated | y2 | 0.011 | 0.036 | 1.000 | 0.51 |
| all simulated | y3 | 0.011 | 0.038 | 1.000 | 0.51 |
| all simulated | y4 | 0.026 | 0.045 | 1.000 | 0.47 |
| Premium arrivals sim, Standard arrivals sim, service hist | y1 | 0.015 | 0.041 | 1.000 | 0.51 |
| Premium arrivals sim, Standard arrivals sim, service hist | y2 | 0.015 | 0.039 | 1.000 | 0.51 |
| Premium arrivals sim, Standard arrivals sim, service hist | y3 | 0.017 | 0.038 | 1.000 | 0.51 |
| Premium arrivals sim, Standard arrivals sim, service hist | y4 | 0.017 | 0.044 | 1.000 | 0.48 |
| Premium arrivals sim, Standard arrivals hist, service sim | y1 | 0.029 | 0.045 | 1.000 | 0.53 |
| Premium arrivals sim, Standard arrivals hist, service sim | y2 | 0.035 | 0.036 | 0.424 | 0.53 |
| Premium arrivals sim, Standard arrivals hist, service sim | y3 | 0.034 | 0.036 | 0.559 | 0.53 |
| Premium arrivals sim, Standard arrivals hist, service sim | y4 | 0.018 | 0.043 | 1.000 | 0.49 |
| Premium arrivals sim, Standard arrivals hist, service hist | y1 | 0.018 | 0.041 | 1.000 | 0.51 |
| Premium arrivals sim, Standard arrivals hist, service hist | y2 | 0.018 | 0.042 | 1.000 | 0.51 |
| Premium arrivals sim, Standard arrivals hist, service hist | y3 | 0.029 | 0.036 | 1.000 | 0.53 |
| Premium arrivals sim, Standard arrivals hist, service hist | y4 | 0.013 | 0.040 | 1.000 | 0.49 |
| Premium arrivals hist, Standard arrivals sim, service sim | y1 | 0.015 | 0.038 | 1.000 | 0.51 |
| Premium arrivals hist, Standard arrivals sim, service sim | y2 | 0.019 | 0.044 | 1.000 | 0.51 |
| Premium arrivals hist, Standard arrivals sim, service sim | y3 | 0.020 | 0.037 | 1.000 | 0.52 |
| Premium arrivals hist, Standard arrivals sim, service sim | y4 | 0.029 | 0.040 | 1.000 | 0.47 |
| Premium arrivals hist, Standard arrivals sim, service hist | y1 | 0.022 | 0.041 | 1.000 | 0.52 |
| Premium arrivals hist, Standard arrivals sim, service hist | y2 | 0.017 | 0.040 | 1.000 | 0.52 |
| Premium arrivals hist, Standard arrivals sim, service hist | y3 | 0.015 | 0.040 | 1.000 | 0.51 |
| Premium arrivals hist, Standard arrivals sim, service hist | y4 | 0.013 | 0.040 | 1.000 | 0.50 |
| Premium arrivals hist, Standard arrivals hist, service sim | y1 | 0.010 | 0.039 | 1.000 | 0.50 |
| Premium arrivals hist, Standard arrivals hist, service sim | y2 | 0.036 | 0.036 | 0.424 | 0.54 |
| Premium arrivals hist, Standard arrivals hist, service sim | y3 | 0.028 | 0.038 | 1.000 | 0.52 |
| Premium arrivals hist, Standard arrivals hist, service sim | y4 | 0.009 | 0.041 | 1.000 | 0.50 |
| arrivals and service hist | y1 | 0.015 | 0.041 | 1.000 | 0.51 |
| arrivals and service hist | y2 | 0.024 | 0.047 | 1.000 | 0.52 |
| arrivals and service hist | y3 | 0.016 | 0.038 | 1.000 | 0.49 |
| arrivals and service hist | y4 | 0.021 | 0.043 | 1.000 | 0.48 |

Mean PIT: about 0.5 if the model is right; above 0.5, the model underpredicts that output; below 0.5, it overpredicts.

**Importance scores** (shares, sum to 1; read with the W values):

| Output | Premium arrivals | Standard arrivals | Service | Logic |
|---|---|---|---|---|
| y1 | 0.06 | 0.10 | 0.04 | 0.80 |
| y2 | 0.19 | 0.18 | 0.22 | 0.41 |
| y3 | 0.02 | 0.01 | 0.01 | 0.97 |
| y4 | 0.04 | 0.05 | 0.06 | 0.86 |
