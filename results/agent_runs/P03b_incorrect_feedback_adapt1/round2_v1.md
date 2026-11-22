## Validation results (round 2)

Historical periods used: 240. Runs per period and configuration: 100. Typical W₁ for a correct model: about 0.02; above about 0.04 is unusual. p-values: calibrated null with 20 refits of the agent fit.py. Each value is the mean over 3 independent runs (different random seeds); the range across runs is shown in brackets. p-values are averaged and approximate.

| Configuration | Output | W₁ | p-value (Holm) |
|---|---|---|---|
| all simulated | y1 | 0.024 [0.016–0.028] | 1.000 |
| all simulated | y2 | 0.020 [0.017–0.026] | 1.000 |
| Premium arrivals sim, Standard arrivals sim, service hist | y1 | 0.022 [0.019–0.027] | 1.000 |
| Premium arrivals sim, Standard arrivals sim, service hist | y2 | 0.016 [0.015–0.017] | 1.000 |
| Premium arrivals sim, Standard arrivals hist, service sim | y1 | 0.024 [0.021–0.025] | 1.000 |
| Premium arrivals sim, Standard arrivals hist, service sim | y2 | 0.012 [0.009–0.013] | 1.000 |
| Premium arrivals sim, Standard arrivals hist, service hist | y1 | 0.023 [0.016–0.032] | 1.000 |
| Premium arrivals sim, Standard arrivals hist, service hist | y2 | 0.013 [0.011–0.014] | 1.000 |
| Premium arrivals hist, Standard arrivals sim, service sim | y1 | 0.019 [0.018–0.022] | 1.000 |
| Premium arrivals hist, Standard arrivals sim, service sim | y2 | 0.021 [0.014–0.029] | 1.000 |
| Premium arrivals hist, Standard arrivals sim, service hist | y1 | 0.012 [0.011–0.013] | 1.000 |
| Premium arrivals hist, Standard arrivals sim, service hist | y2 | 0.017 [0.014–0.020] | 1.000 |
| Premium arrivals hist, Standard arrivals hist, service sim | y1 | 0.015 [0.013–0.018] | 1.000 |
| Premium arrivals hist, Standard arrivals hist, service sim | y2 | 0.013 [0.011–0.014] | 1.000 |
| full replay | y1 | 0.035 [0.019–0.043] | 0.165 |
| full replay | y2 | 0.028 [0.017–0.041] | 0.263 |

**Importance scores (shares, sum to 1):**

| Output | Arrivals P | Arrivals S | Service | Logic |
|---|---|---|---|---|
| y1 | 0.07 | 0.10 | 0.14 | 0.69 |
| y2 | 0.17 | 0.11 | 0.12 | 0.60 |
