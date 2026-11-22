## Validation results

Historical periods used: 240. Runs per period and configuration: 100. Typical W₁ for a correct model: about 0.02; above about 0.04 is unusual. p-values: calibrated null with 20 refits of the agent fit.py.

| Configuration | Output | W₁ | p-value (Holm) |
|---|---|---|---|
| all simulated | y1 | 0.030 | 1.000 |
| all simulated | y2 | 0.035 | 0.479 |
| Premium arrivals sim, Standard arrivals sim, service hist | y1 | 0.022 | 1.000 |
| Premium arrivals sim, Standard arrivals sim, service hist | y2 | 0.037 | 0.479 |
| Premium arrivals sim, Standard arrivals hist, service sim | y1 | 0.018 | 1.000 |
| Premium arrivals sim, Standard arrivals hist, service sim | y2 | 0.035 | 0.479 |
| Premium arrivals sim, Standard arrivals hist, service hist | y1 | 0.018 | 1.000 |
| Premium arrivals sim, Standard arrivals hist, service hist | y2 | 0.058 | 0.014 |
| Premium arrivals hist, Standard arrivals sim, service sim | y1 | 0.010 | 1.000 |
| Premium arrivals hist, Standard arrivals sim, service sim | y2 | 0.019 | 1.000 |
| Premium arrivals hist, Standard arrivals sim, service hist | y1 | 0.020 | 1.000 |
| Premium arrivals hist, Standard arrivals sim, service hist | y2 | 0.019 | 1.000 |
| Premium arrivals hist, Standard arrivals hist, service sim | y1 | 0.023 | 1.000 |
| Premium arrivals hist, Standard arrivals hist, service sim | y2 | 0.010 | 1.000 |
| full replay | y1 | 0.026 | 0.221 |
| full replay | y2 | 0.019 | 0.457 |

**Importance scores (shares, sum to 1):**

| Output | Arrivals P | Arrivals S | Service | Logic |
|---|---|---|---|---|
| y1 | 0.20 | 0.07 | 0.04 | 0.68 |
| y2 | 0.70 | 0.07 | 0.06 | 0.17 |
