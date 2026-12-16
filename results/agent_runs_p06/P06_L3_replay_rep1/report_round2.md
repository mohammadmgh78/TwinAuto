## Validation results (round2)

Data: days 1–15.

### Part 1. Logic: step replay

Every instant with a real event was replayed: the simulator was started in the recorded state just before it, with the recorded inputs, and run to the next recorded event. Steps: 9132; steps with a mismatch: 0.

| Component | Decisions checked | Mismatches |
|---|---|---|
| C1 start or idle | 6811 | 0 |
| C2 type choice | 1091 | 0 |
| C3 order within Premium | 1838 | 0 |
| C4 order within Standard | 2736 | 0 |
| C5 which agent | 4574 | 0 |
| timing | 9132 (steps checked) | 0 |
| state bookkeeping | 9132 (steps checked) | 0 |

C2 is a decision only when both types are waiting. C3 and C4 count the starts of each type. Timing and bookkeeping are checked only in steps where every decision matched.

### Part 2. Input models: subtrace-conditional

Test: univariate W1. Data: days 1–15, 240 periods. Runs per period and configuration: 50. p-values: calibrated null from 20 refits of fit.py; Holm-adjusted across the tested configurations for each output. Full replay (all inputs historical) is not tested.

W measures how far the PIT values are from uniform. Compare it with "95% if correct", the value W stays below 95% of the time when the model is right.

| Configuration | Output | W | 95% if correct | p-value (Holm) | Mean PIT |
|---|---|---|---|---|---|
| all simulated | y1 | 0.024 | 0.036 | 0.785 | 0.49 |
| all simulated | y2 | 0.026 | 0.040 | 0.935 | 0.48 |
| Premium arrivals sim, Standard arrivals sim, service hist | y1 | 0.016 | 0.039 | 0.893 | 0.51 |
| Premium arrivals sim, Standard arrivals sim, service hist | y2 | 0.010 | 0.038 | 1.000 | 0.51 |
| Premium arrivals sim, Standard arrivals hist, service sim | y1 | 0.042 | 0.044 | 0.350 | 0.49 |
| Premium arrivals sim, Standard arrivals hist, service sim | y2 | 0.047 | 0.046 | 0.294 | 0.47 |
| Premium arrivals sim, Standard arrivals hist, service hist | y1 | 0.030 | 0.034 | 0.350 | 0.48 |
| Premium arrivals sim, Standard arrivals hist, service hist | y2 | 0.012 | 0.036 | 1.000 | 0.50 |
| Premium arrivals hist, Standard arrivals sim, service sim | y1 | 0.042 | 0.043 | 0.342 | 0.47 |
| Premium arrivals hist, Standard arrivals sim, service sim | y2 | 0.033 | 0.045 | 0.719 | 0.49 |
| Premium arrivals hist, Standard arrivals sim, service hist | y1 | 0.021 | 0.043 | 0.893 | 0.52 |
| Premium arrivals hist, Standard arrivals sim, service hist | y2 | 0.012 | 0.042 | 1.000 | 0.50 |
| Premium arrivals hist, Standard arrivals hist, service sim | y1 | 0.055 | 0.038 | 0.021 | 0.46 |
| Premium arrivals hist, Standard arrivals hist, service sim | y2 | 0.064 | 0.043 | 0.021 | 0.48 |

Mean PIT: about 0.5 if the model is right; above 0.5, the model underpredicts that output; below 0.5, it overpredicts.

**Importance scores** (shares, sum to 1; read with the W values):

| Output | Premium arrivals | Standard arrivals | Service | Logic |
|---|---|---|---|---|
| y1 | 0.11 | 0.13 | 0.62 | 0.14 |
| y2 | 0.12 | 0.13 | 0.68 | 0.07 |
