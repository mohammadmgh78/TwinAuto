## Validation results (round4)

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
| all simulated | y1 | 0.024 | 0.040 | 1.000 | 0.52 |
| all simulated | y2 | 0.017 | 0.042 | 1.000 | 0.52 |
| all simulated | y3 | 0.021 | 0.042 | 1.000 | 0.48 |
| all simulated | y4 | 0.013 | 0.040 | 1.000 | 0.50 |
| Premium arrivals sim, Standard arrivals sim, service hist | y1 | 0.025 | 0.040 | 1.000 | 0.52 |
| Premium arrivals sim, Standard arrivals sim, service hist | y2 | 0.019 | 0.045 | 1.000 | 0.52 |
| Premium arrivals sim, Standard arrivals sim, service hist | y3 | 0.020 | 0.040 | 1.000 | 0.51 |
| Premium arrivals sim, Standard arrivals sim, service hist | y4 | 0.025 | 0.041 | 1.000 | 0.47 |
| Premium arrivals sim, Standard arrivals hist, service sim | y1 | 0.038 | 0.039 | 0.448 | 0.54 |
| Premium arrivals sim, Standard arrivals hist, service sim | y2 | 0.021 | 0.038 | 1.000 | 0.52 |
| Premium arrivals sim, Standard arrivals hist, service sim | y3 | 0.021 | 0.039 | 1.000 | 0.52 |
| Premium arrivals sim, Standard arrivals hist, service sim | y4 | 0.015 | 0.038 | 1.000 | 0.49 |
| Premium arrivals sim, Standard arrivals hist, service hist | y1 | 0.033 | 0.039 | 0.755 | 0.53 |
| Premium arrivals sim, Standard arrivals hist, service hist | y2 | 0.012 | 0.037 | 1.000 | 0.51 |
| Premium arrivals sim, Standard arrivals hist, service hist | y3 | 0.041 | 0.039 | 0.280 | 0.54 |
| Premium arrivals sim, Standard arrivals hist, service hist | y4 | 0.014 | 0.044 | 1.000 | 0.49 |
| Premium arrivals hist, Standard arrivals sim, service sim | y1 | 0.019 | 0.037 | 1.000 | 0.52 |
| Premium arrivals hist, Standard arrivals sim, service sim | y2 | 0.024 | 0.040 | 1.000 | 0.52 |
| Premium arrivals hist, Standard arrivals sim, service sim | y3 | 0.019 | 0.035 | 1.000 | 0.51 |
| Premium arrivals hist, Standard arrivals sim, service sim | y4 | 0.013 | 0.045 | 1.000 | 0.49 |
| Premium arrivals hist, Standard arrivals sim, service hist | y1 | 0.017 | 0.040 | 1.000 | 0.51 |
| Premium arrivals hist, Standard arrivals sim, service hist | y2 | 0.027 | 0.049 | 1.000 | 0.53 |
| Premium arrivals hist, Standard arrivals sim, service hist | y3 | 0.019 | 0.039 | 1.000 | 0.52 |
| Premium arrivals hist, Standard arrivals sim, service hist | y4 | 0.013 | 0.040 | 1.000 | 0.50 |
| Premium arrivals hist, Standard arrivals hist, service sim | y1 | 0.013 | 0.038 | 1.000 | 0.50 |
| Premium arrivals hist, Standard arrivals hist, service sim | y2 | 0.036 | 0.039 | 0.559 | 0.54 |
| Premium arrivals hist, Standard arrivals hist, service sim | y3 | 0.012 | 0.037 | 1.000 | 0.50 |
| Premium arrivals hist, Standard arrivals hist, service sim | y4 | 0.034 | 0.043 | 0.991 | 0.47 |
| arrivals and service hist | y1 | 0.017 | 0.038 | 1.000 | 0.51 |
| arrivals and service hist | y2 | 0.019 | 0.043 | 1.000 | 0.51 |
| arrivals and service hist | y3 | 0.017 | 0.039 | 1.000 | 0.51 |
| arrivals and service hist | y4 | 0.018 | 0.041 | 1.000 | 0.49 |

Mean PIT: about 0.5 if the model is right; above 0.5, the model underpredicts that output; below 0.5, it overpredicts.

**Importance scores** (shares, sum to 1; read with the W values):

| Output | Premium arrivals | Standard arrivals | Service | Logic |
|---|---|---|---|---|
| y1 | 0.10 | 0.20 | 0.02 | 0.68 |
| y2 | 0.20 | 0.12 | 0.05 | 0.63 |
| y3 | 0.01 | 0.01 | 0.01 | 0.97 |
| y4 | 0.04 | 0.06 | 0.14 | 0.76 |
