## Validation results (round 1)

Historical periods used: 240. Runs per period and configuration: 100. Typical W₁ for a correct model: about 0.02; above about 0.04 is unusual. p-values: calibrated null with 20 refits of the agent fit.py. Each value is the mean over 3 independent runs (different random seeds); the range across runs is shown in brackets. p-values are averaged and approximate.

| Configuration | Output | W₁ | p-value (Holm) |
|---|---|---|---|
| all simulated | y1 | 0.031 [0.025–0.035] | 0.642 |
| all simulated | y2 | 0.010 [0.008–0.012] | 1.000 |
| Premium arrivals sim, Standard arrivals sim, service hist | y1 | 0.028 [0.026–0.031] | 0.742 |
| Premium arrivals sim, Standard arrivals sim, service hist | y2 | 0.020 [0.017–0.022] | 1.000 |
| Premium arrivals sim, Standard arrivals hist, service sim | y1 | 0.025 [0.022–0.029] | 0.763 |
| Premium arrivals sim, Standard arrivals hist, service sim | y2 | 0.017 [0.015–0.018] | 1.000 |
| Premium arrivals sim, Standard arrivals hist, service hist | y1 | 0.017 [0.015–0.018] | 0.788 |
| Premium arrivals sim, Standard arrivals hist, service hist | y2 | 0.043 [0.039–0.050] | 0.340 |
| Premium arrivals hist, Standard arrivals sim, service sim | y1 | 0.042 [0.036–0.045] | 0.318 |
| Premium arrivals hist, Standard arrivals sim, service sim | y2 | 0.016 [0.013–0.023] | 1.000 |
| Premium arrivals hist, Standard arrivals sim, service hist | y1 | 0.044 [0.026–0.058] | 0.324 |
| Premium arrivals hist, Standard arrivals sim, service hist | y2 | 0.022 [0.021–0.022] | 1.000 |
| Premium arrivals hist, Standard arrivals hist, service sim | y1 | 0.039 [0.033–0.052] | 0.472 |
| Premium arrivals hist, Standard arrivals hist, service sim | y2 | 0.038 [0.035–0.042] | 0.529 |
| full replay | y1 | 0.123 [0.115–0.137] | 0.000 |
| full replay | y2 | 0.148 [0.133–0.159] | 0.000 |

**Importance scores (shares, sum to 1):**

| Output | Arrivals P | Arrivals S | Service | Logic |
|---|---|---|---|---|
| y1 | 0.24 | 0.39 | 0.22 | 0.14 |
| y2 | 0.32 | 0.15 | 0.32 | 0.21 |
