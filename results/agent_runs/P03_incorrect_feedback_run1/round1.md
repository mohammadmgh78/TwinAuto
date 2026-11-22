## Validation results (round 1)

Historical periods used: 240. Runs per period and configuration: 100. Typical W₁ for a correct model: about 0.02; above about 0.04 is unusual. p-values: calibrated null with 20 refits of the agent fit.py.

| Configuration | Output | W₁ | p-value (Holm) |
|---|---|---|---|
| all simulated | y1 | 0.015 | 1.000 |
| all simulated | y2 | 0.025 | 1.000 |
| Premium arrivals sim, Standard arrivals sim, service hist | y1 | 0.027 | 1.000 |
| Premium arrivals sim, Standard arrivals sim, service hist | y2 | 0.019 | 1.000 |
| Premium arrivals sim, Standard arrivals hist, service sim | y1 | 0.023 | 1.000 |
| Premium arrivals sim, Standard arrivals hist, service sim | y2 | 0.018 | 1.000 |
| Premium arrivals sim, Standard arrivals hist, service hist | y1 | 0.038 | 0.608 |
| Premium arrivals sim, Standard arrivals hist, service hist | y2 | 0.032 | 1.000 |
| Premium arrivals hist, Standard arrivals sim, service sim | y1 | 0.021 | 1.000 |
| Premium arrivals hist, Standard arrivals sim, service sim | y2 | 0.019 | 1.000 |
| Premium arrivals hist, Standard arrivals sim, service hist | y1 | 0.027 | 1.000 |
| Premium arrivals hist, Standard arrivals sim, service hist | y2 | 0.013 | 1.000 |
| Premium arrivals hist, Standard arrivals hist, service sim | y1 | 0.034 | 0.803 |
| Premium arrivals hist, Standard arrivals hist, service sim | y2 | 0.015 | 1.000 |
| full replay | y1 | 0.017 | 0.567 |
| full replay | y2 | 0.021 | 0.361 |

**Importance scores (shares, sum to 1):**

| Output | Arrivals P | Arrivals S | Service | Logic |
|---|---|---|---|---|
| y1 | 0.06 | 0.03 | 0.18 | 0.73 |
| y2 | 0.12 | 0.08 | 0.09 | 0.70 |
