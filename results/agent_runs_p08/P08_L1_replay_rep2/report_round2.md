## Validation results (round2)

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
| all simulated | y1 | 0.046 | 0.040 | 0.064 | 0.55 |
| all simulated | y2 | 0.030 | 0.039 | 0.417 | 0.47 |
| all simulated | y3 | 0.081 | 0.037 | 0.008 | 0.42 |
| all simulated | y4 | 0.060 | 0.037 | 0.015 | 0.56 |
| Premium arrivals sim, Standard arrivals sim, service hist | y1 | 0.050 | 0.041 | 0.064 | 0.55 |
| Premium arrivals sim, Standard arrivals sim, service hist | y2 | 0.036 | 0.041 | 0.355 | 0.47 |
| Premium arrivals sim, Standard arrivals sim, service hist | y3 | 0.103 | 0.039 | 0.008 | 0.40 |
| Premium arrivals sim, Standard arrivals sim, service hist | y4 | 0.069 | 0.038 | 0.008 | 0.57 |
| Premium arrivals sim, Standard arrivals hist, service sim | y1 | 0.057 | 0.036 | 0.015 | 0.56 |
| Premium arrivals sim, Standard arrivals hist, service sim | y2 | 0.040 | 0.039 | 0.270 | 0.47 |
| Premium arrivals sim, Standard arrivals hist, service sim | y3 | 0.075 | 0.039 | 0.008 | 0.42 |
| Premium arrivals sim, Standard arrivals hist, service sim | y4 | 0.048 | 0.046 | 0.041 | 0.55 |
| Premium arrivals sim, Standard arrivals hist, service hist | y1 | 0.051 | 0.041 | 0.064 | 0.55 |
| Premium arrivals sim, Standard arrivals hist, service hist | y2 | 0.051 | 0.041 | 0.077 | 0.45 |
| Premium arrivals sim, Standard arrivals hist, service hist | y3 | 0.077 | 0.037 | 0.008 | 0.42 |
| Premium arrivals sim, Standard arrivals hist, service hist | y4 | 0.060 | 0.038 | 0.015 | 0.56 |
| Premium arrivals hist, Standard arrivals sim, service sim | y1 | 0.055 | 0.035 | 0.012 | 0.56 |
| Premium arrivals hist, Standard arrivals sim, service sim | y2 | 0.022 | 0.047 | 0.440 | 0.48 |
| Premium arrivals hist, Standard arrivals sim, service sim | y3 | 0.083 | 0.037 | 0.008 | 0.42 |
| Premium arrivals hist, Standard arrivals sim, service sim | y4 | 0.092 | 0.043 | 0.008 | 0.59 |
| Premium arrivals hist, Standard arrivals sim, service hist | y1 | 0.056 | 0.036 | 0.008 | 0.56 |
| Premium arrivals hist, Standard arrivals sim, service hist | y2 | 0.030 | 0.041 | 0.417 | 0.47 |
| Premium arrivals hist, Standard arrivals sim, service hist | y3 | 0.104 | 0.039 | 0.008 | 0.40 |
| Premium arrivals hist, Standard arrivals sim, service hist | y4 | 0.061 | 0.041 | 0.015 | 0.56 |
| Premium arrivals hist, Standard arrivals hist, service sim | y1 | 0.040 | 0.042 | 0.064 | 0.54 |
| Premium arrivals hist, Standard arrivals hist, service sim | y2 | 0.042 | 0.044 | 0.355 | 0.46 |
| Premium arrivals hist, Standard arrivals hist, service sim | y3 | 0.088 | 0.037 | 0.008 | 0.41 |
| Premium arrivals hist, Standard arrivals hist, service sim | y4 | 0.063 | 0.048 | 0.020 | 0.56 |
| arrivals and service hist | y1 | 0.074 | 0.040 | 0.008 | 0.57 |
| arrivals and service hist | y2 | 0.080 | 0.043 | 0.008 | 0.42 |
| arrivals and service hist | y3 | 0.083 | 0.037 | 0.008 | 0.42 |
| arrivals and service hist | y4 | 0.099 | 0.045 | 0.008 | 0.60 |

Mean PIT: about 0.5 if the model is right; above 0.5, the model underpredicts that output; below 0.5, it overpredicts.

**Importance scores** (shares, sum to 1; read with the W values):

| Output | Premium arrivals | Standard arrivals | Service | Logic |
|---|---|---|---|---|
| y1 | 0.07 | 0.09 | 0.03 | 0.81 |
| y2 | 0.05 | 0.32 | 0.17 | 0.46 |
| y3 | 0.03 | 0.04 | 0.04 | 0.89 |
| y4 | 0.10 | 0.06 | 0.05 | 0.79 |
