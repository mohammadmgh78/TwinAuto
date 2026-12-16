## Validation results (round2)

Data: days 1–15.

### Part 1. Logic: step replay

Every instant with a real event was replayed: the simulator was started in the recorded state just before it, with the recorded inputs, and run to the next recorded event. Steps: 9390; steps with a mismatch: 0.

| Component | Decisions checked | Mismatches |
|---|---|---|
| C1 start or idle | 7229 | 0 |
| C2 type choice | 1335 | 0 |
| C3 order within Premium | 1843 | 0 |
| C4 order within Standard | 2859 | 0 |
| C5 which agent | 4702 | 0 |
| timing | 9390 (steps checked) | 0 |
| state bookkeeping | 9390 (steps checked) | 0 |

C2 is a decision only when both types are waiting. C3 and C4 count the starts of each type. Timing and bookkeeping are checked only in steps where every decision matched.

### Part 2. Input models: subtrace-conditional

Test: univariate W1. Data: days 1–15, 240 periods. Runs per period and configuration: 50. p-values: calibrated null from 20 refits of fit.py; Holm-adjusted across the tested configurations for each output. Full replay (all inputs historical) is not tested.

W measures how far the PIT values are from uniform. Compare it with "95% if correct", the value W stays below 95% of the time when the model is right.

| Configuration | Output | W | 95% if correct | p-value (Holm) | Mean PIT |
|---|---|---|---|---|---|
| all simulated | y1 | 0.025 | 0.050 | 1.000 | 0.53 |
| all simulated | y2 | 0.009 | 0.050 | 1.000 | 0.51 |
| Premium arrivals sim, Standard arrivals sim, service hist | y1 | 0.039 | 0.036 | 0.252 | 0.54 |
| Premium arrivals sim, Standard arrivals sim, service hist | y2 | 0.013 | 0.040 | 1.000 | 0.50 |
| Premium arrivals sim, Standard arrivals hist, service sim | y1 | 0.037 | 0.038 | 0.342 | 0.54 |
| Premium arrivals sim, Standard arrivals hist, service sim | y2 | 0.016 | 0.040 | 1.000 | 0.52 |
| Premium arrivals sim, Standard arrivals hist, service hist | y1 | 0.034 | 0.041 | 0.619 | 0.53 |
| Premium arrivals sim, Standard arrivals hist, service hist | y2 | 0.021 | 0.043 | 1.000 | 0.51 |
| Premium arrivals hist, Standard arrivals sim, service sim | y1 | 0.025 | 0.040 | 1.000 | 0.52 |
| Premium arrivals hist, Standard arrivals sim, service sim | y2 | 0.013 | 0.048 | 1.000 | 0.50 |
| Premium arrivals hist, Standard arrivals sim, service hist | y1 | 0.012 | 0.043 | 1.000 | 0.51 |
| Premium arrivals hist, Standard arrivals sim, service hist | y2 | 0.020 | 0.045 | 1.000 | 0.49 |
| Premium arrivals hist, Standard arrivals hist, service sim | y1 | 0.013 | 0.038 | 1.000 | 0.51 |
| Premium arrivals hist, Standard arrivals hist, service sim | y2 | 0.018 | 0.040 | 1.000 | 0.48 |

Mean PIT: about 0.5 if the model is right; above 0.5, the model underpredicts that output; below 0.5, it overpredicts.

**Importance scores** (shares, sum to 1; read with the W values):

| Output | Premium arrivals | Standard arrivals | Service | Logic |
|---|---|---|---|---|
| y1 | 0.62 | 0.04 | 0.07 | 0.27 |
| y2 | 0.06 | 0.07 | 0.15 | 0.72 |
