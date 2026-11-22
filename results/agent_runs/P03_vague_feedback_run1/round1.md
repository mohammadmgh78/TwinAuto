## Validation results (round 1)

Historical periods used: 240. Runs per period and configuration: 100. Typical W₁ for a correct model: about 0.02; above about 0.04 is unusual. p-values: calibrated null with 20 refits of the agent fit.py.

| Configuration | Output | W₁ | p-value (Holm) |
|---|---|---|---|
| all simulated | y1 | 0.028 | 0.762 |
| all simulated | y2 | 0.021 | 1.000 |
| Premium arrivals sim, Standard arrivals sim, service hist | y1 | 0.035 | 0.762 |
| Premium arrivals sim, Standard arrivals sim, service hist | y2 | 0.028 | 1.000 |
| Premium arrivals sim, Standard arrivals hist, service sim | y1 | 0.011 | 1.000 |
| Premium arrivals sim, Standard arrivals hist, service sim | y2 | 0.018 | 1.000 |
| Premium arrivals sim, Standard arrivals hist, service hist | y1 | 0.032 | 0.762 |
| Premium arrivals sim, Standard arrivals hist, service hist | y2 | 0.030 | 1.000 |
| Premium arrivals hist, Standard arrivals sim, service sim | y1 | 0.024 | 1.000 |
| Premium arrivals hist, Standard arrivals sim, service sim | y2 | 0.015 | 1.000 |
| Premium arrivals hist, Standard arrivals sim, service hist | y1 | 0.018 | 1.000 |
| Premium arrivals hist, Standard arrivals sim, service hist | y2 | 0.026 | 1.000 |
| Premium arrivals hist, Standard arrivals hist, service sim | y1 | 0.021 | 1.000 |
| Premium arrivals hist, Standard arrivals hist, service sim | y2 | 0.015 | 1.000 |
| full replay | y1 | 0.034 | 0.077 |
| full replay | y2 | 0.020 | 0.406 |

**Importance scores (shares, sum to 1):**

| Output | Arrivals P | Arrivals S | Service | Logic |
|---|---|---|---|---|
| y1 | 0.11 | 0.05 | 0.11 | 0.72 |
| y2 | 0.06 | 0.12 | 0.13 | 0.69 |
