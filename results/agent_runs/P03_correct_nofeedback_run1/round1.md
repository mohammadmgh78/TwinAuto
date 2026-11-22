## Validation results (round 1)

Historical periods used: 240. Runs per period and configuration: 100. Typical W₁ for a correct model: about 0.02; above about 0.04 is unusual. p-values: calibrated null with 20 refits of the agent fit.py.

| Configuration | Output | W₁ | p-value (Holm) |
|---|---|---|---|
| all simulated | y1 | 0.029 | 0.764 |
| all simulated | y2 | 0.020 | 1.000 |
| Premium arrivals sim, Standard arrivals sim, service hist | y1 | 0.032 | 0.581 |
| Premium arrivals sim, Standard arrivals sim, service hist | y2 | 0.030 | 0.725 |
| Premium arrivals sim, Standard arrivals hist, service sim | y1 | 0.020 | 0.995 |
| Premium arrivals sim, Standard arrivals hist, service sim | y2 | 0.017 | 1.000 |
| Premium arrivals sim, Standard arrivals hist, service hist | y1 | 0.028 | 0.764 |
| Premium arrivals sim, Standard arrivals hist, service hist | y2 | 0.035 | 0.469 |
| Premium arrivals hist, Standard arrivals sim, service sim | y1 | 0.039 | 0.385 |
| Premium arrivals hist, Standard arrivals sim, service sim | y2 | 0.021 | 1.000 |
| Premium arrivals hist, Standard arrivals sim, service hist | y1 | 0.023 | 0.995 |
| Premium arrivals hist, Standard arrivals sim, service hist | y2 | 0.022 | 1.000 |
| Premium arrivals hist, Standard arrivals hist, service sim | y1 | 0.020 | 0.995 |
| Premium arrivals hist, Standard arrivals hist, service sim | y2 | 0.012 | 1.000 |
| full replay | y1 | 0.020 | 0.425 |
| full replay | y2 | 0.021 | 0.373 |

**Importance scores (shares, sum to 1):**

| Output | Arrivals P | Arrivals S | Service | Logic |
|---|---|---|---|---|
| y1 | 0.07 | 0.07 | 0.12 | 0.73 |
| y2 | 0.15 | 0.08 | 0.15 | 0.62 |
