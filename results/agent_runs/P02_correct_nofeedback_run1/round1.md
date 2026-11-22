## Validation results (round 1)

Historical periods used: 240. Runs per period and configuration: 100. Typical W₁ for a correct model: about 0.02; above about 0.04 is unusual. p-values: calibrated null with 20 refits of the agent fit.py.

| Configuration | Output | W₁ | p-value (Holm) |
|---|---|---|---|
| all simulated | y1 | 0.008 | 1.000 |
| all simulated | y2 | 0.020 | 1.000 |
| Premium arrivals sim, Standard arrivals sim, service hist | y1 | 0.006 | 1.000 |
| Premium arrivals sim, Standard arrivals sim, service hist | y2 | 0.027 | 1.000 |
| Premium arrivals sim, Standard arrivals hist, service sim | y1 | 0.018 | 1.000 |
| Premium arrivals sim, Standard arrivals hist, service sim | y2 | 0.015 | 1.000 |
| Premium arrivals sim, Standard arrivals hist, service hist | y1 | 0.014 | 1.000 |
| Premium arrivals sim, Standard arrivals hist, service hist | y2 | 0.008 | 1.000 |
| Premium arrivals hist, Standard arrivals sim, service sim | y1 | 0.017 | 1.000 |
| Premium arrivals hist, Standard arrivals sim, service sim | y2 | 0.014 | 1.000 |
| Premium arrivals hist, Standard arrivals sim, service hist | y1 | 0.017 | 1.000 |
| Premium arrivals hist, Standard arrivals sim, service hist | y2 | 0.015 | 1.000 |
| Premium arrivals hist, Standard arrivals hist, service sim | y1 | 0.015 | 1.000 |
| Premium arrivals hist, Standard arrivals hist, service sim | y2 | 0.011 | 1.000 |
| full replay | y1 | 0.011 | 0.913 |
| full replay | y2 | 0.017 | 0.561 |

**Importance scores (shares, sum to 1):**

| Output | Arrivals P | Arrivals S | Service | Logic |
|---|---|---|---|---|
| y1 | 0.11 | 0.03 | 0.02 | 0.83 |
| y2 | 0.06 | 0.05 | 0.12 | 0.77 |
