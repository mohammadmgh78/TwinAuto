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
| all simulated | y1 | 0.022 | 0.046 | 0.366 | 0.52 |
| all simulated | y2 | 0.035 | 0.042 | 0.420 | 0.47 |
| all simulated | y3 | 0.070 | 0.037 | 0.008 | 0.43 |
| all simulated | y4 | 0.047 | 0.038 | 0.018 | 0.55 |
| Premium arrivals sim, Standard arrivals sim, service hist | y1 | 0.039 | 0.035 | 0.048 | 0.54 |
| Premium arrivals sim, Standard arrivals sim, service hist | y2 | 0.038 | 0.042 | 0.345 | 0.47 |
| Premium arrivals sim, Standard arrivals sim, service hist | y3 | 0.075 | 0.039 | 0.008 | 0.42 |
| Premium arrivals sim, Standard arrivals sim, service hist | y4 | 0.065 | 0.041 | 0.009 | 0.56 |
| Premium arrivals sim, Standard arrivals hist, service sim | y1 | 0.058 | 0.036 | 0.018 | 0.56 |
| Premium arrivals sim, Standard arrivals hist, service sim | y2 | 0.034 | 0.041 | 0.420 | 0.47 |
| Premium arrivals sim, Standard arrivals hist, service sim | y3 | 0.086 | 0.039 | 0.008 | 0.41 |
| Premium arrivals sim, Standard arrivals hist, service sim | y4 | 0.090 | 0.039 | 0.008 | 0.59 |
| Premium arrivals sim, Standard arrivals hist, service hist | y1 | 0.066 | 0.038 | 0.008 | 0.57 |
| Premium arrivals sim, Standard arrivals hist, service hist | y2 | 0.055 | 0.035 | 0.008 | 0.45 |
| Premium arrivals sim, Standard arrivals hist, service hist | y3 | 0.070 | 0.040 | 0.008 | 0.43 |
| Premium arrivals sim, Standard arrivals hist, service hist | y4 | 0.096 | 0.043 | 0.008 | 0.60 |
| Premium arrivals hist, Standard arrivals sim, service sim | y1 | 0.060 | 0.041 | 0.018 | 0.56 |
| Premium arrivals hist, Standard arrivals sim, service sim | y2 | 0.021 | 0.043 | 0.420 | 0.48 |
| Premium arrivals hist, Standard arrivals sim, service sim | y3 | 0.088 | 0.037 | 0.008 | 0.41 |
| Premium arrivals hist, Standard arrivals sim, service sim | y4 | 0.053 | 0.040 | 0.018 | 0.55 |
| Premium arrivals hist, Standard arrivals sim, service hist | y1 | 0.061 | 0.040 | 0.018 | 0.56 |
| Premium arrivals hist, Standard arrivals sim, service hist | y2 | 0.030 | 0.042 | 0.420 | 0.47 |
| Premium arrivals hist, Standard arrivals sim, service hist | y3 | 0.110 | 0.041 | 0.008 | 0.39 |
| Premium arrivals hist, Standard arrivals sim, service hist | y4 | 0.060 | 0.037 | 0.008 | 0.56 |
| Premium arrivals hist, Standard arrivals hist, service sim | y1 | 0.056 | 0.037 | 0.018 | 0.55 |
| Premium arrivals hist, Standard arrivals hist, service sim | y2 | 0.043 | 0.037 | 0.114 | 0.46 |
| Premium arrivals hist, Standard arrivals hist, service sim | y3 | 0.071 | 0.040 | 0.008 | 0.43 |
| Premium arrivals hist, Standard arrivals hist, service sim | y4 | 0.077 | 0.040 | 0.008 | 0.58 |
| arrivals and service hist | y1 | 0.072 | 0.042 | 0.008 | 0.57 |
| arrivals and service hist | y2 | 0.064 | 0.041 | 0.014 | 0.44 |
| arrivals and service hist | y3 | 0.091 | 0.038 | 0.008 | 0.41 |
| arrivals and service hist | y4 | 0.094 | 0.043 | 0.008 | 0.59 |

Mean PIT: about 0.5 if the model is right; above 0.5, the model underpredicts that output; below 0.5, it overpredicts.

**Importance scores** (shares, sum to 1; read with the W values):

| Output | Premium arrivals | Standard arrivals | Service | Logic |
|---|---|---|---|---|
| y1 | 0.11 | 0.07 | 0.12 | 0.70 |
| y2 | 0.08 | 0.22 | 0.25 | 0.45 |
| y3 | 0.02 | 0.03 | 0.03 | 0.92 |
| y4 | 0.08 | 0.07 | 0.03 | 0.82 |
