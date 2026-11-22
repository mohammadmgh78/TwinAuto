## Validation results (round 1)

Historical periods used: 240. Runs per period and configuration: 100. Typical W₁ for a correct model: about 0.02; above about 0.04 is unusual.

| Configuration | Output | W₁ | p-value (Holm) |
|---|---|---|---|
| all simulated | y1 | 0.014 | 1.000 |
| all simulated | y2 | 0.022 | 0.651 |
| service historical | y1 | 0.034 | 0.235 |
| service historical | y2 | 0.017 | 0.651 |
| arrivals historical | y1 | 0.013 | 1.000 |
| arrivals historical | y2 | 0.029 | 0.429 |
| full replay | y1 | 0.018 | 0.531 |
| full replay | y2 | 0.022 | 0.335 |

**Importance scores (shares, sum to 1):**

| Output | Arrivals | Service | Logic |
|---|---|---|---|
| y1 | 0.15 | 0.31 | 0.55 |
| y2 | 0.04 | 0.02 | 0.94 |
