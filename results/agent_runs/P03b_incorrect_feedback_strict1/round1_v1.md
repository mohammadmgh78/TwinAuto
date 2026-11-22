## Validation results (round 1)

Historical periods used: 240. Runs per period and configuration: 100. Typical W₁ for a correct model: about 0.02; above about 0.04 is unusual. p-values: calibrated null with 20 refits of the agent fit.py. Each value is the mean over 3 independent runs (different random seeds); the range across runs is shown in brackets. p-values are averaged and approximate.

| Configuration | Output | W₁ | p-value (Holm) |
|---|---|---|---|
| all simulated | y1 | 0.033 [0.030–0.035] | 0.580 |
| all simulated | y2 | 0.012 [0.011–0.013] | 1.000 |
| Premium arrivals sim, Standard arrivals sim, service hist | y1 | 0.029 [0.027–0.030] | 0.589 |
| Premium arrivals sim, Standard arrivals sim, service hist | y2 | 0.018 [0.012–0.023] | 1.000 |
| Premium arrivals sim, Standard arrivals hist, service sim | y1 | 0.024 [0.020–0.026] | 0.713 |
| Premium arrivals sim, Standard arrivals hist, service sim | y2 | 0.021 [0.016–0.025] | 1.000 |
| Premium arrivals sim, Standard arrivals hist, service hist | y1 | 0.018 [0.015–0.020] | 0.730 |
| Premium arrivals sim, Standard arrivals hist, service hist | y2 | 0.037 [0.037–0.038] | 0.505 |
| Premium arrivals hist, Standard arrivals sim, service sim | y1 | 0.036 [0.034–0.037] | 0.510 |
| Premium arrivals hist, Standard arrivals sim, service sim | y2 | 0.015 [0.014–0.017] | 1.000 |
| Premium arrivals hist, Standard arrivals sim, service hist | y1 | 0.043 [0.038–0.045] | 0.254 |
| Premium arrivals hist, Standard arrivals sim, service hist | y2 | 0.021 [0.018–0.025] | 1.000 |
| Premium arrivals hist, Standard arrivals hist, service sim | y1 | 0.036 [0.033–0.040] | 0.486 |
| Premium arrivals hist, Standard arrivals hist, service sim | y2 | 0.038 [0.030–0.042] | 0.588 |
| full replay | y1 | 0.105 [0.104–0.107] | 0.000 |
| full replay | y2 | 0.139 [0.131–0.145] | 0.000 |

**Importance scores (shares, sum to 1):**

| Output | Arrivals P | Arrivals S | Service | Logic |
|---|---|---|---|---|
| y1 | 0.25 | 0.38 | 0.23 | 0.14 |
| y2 | 0.31 | 0.15 | 0.34 | 0.20 |
