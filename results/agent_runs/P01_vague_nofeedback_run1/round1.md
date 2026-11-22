## Validation results (round 1)

Historical periods used: 240. Runs per period and configuration: 100. Typical W₁ for a correct model: about 0.02; above about 0.04 is unusual.

| Configuration | Output | W₁ | p-value (Holm) |
|---|---|---|---|
| all simulated | y1 | 0.011 | 1.000 |
| all simulated | y2 | 0.019 | 0.905 |
| service historical | y1 | 0.031 | 0.338 |
| service historical | y2 | 0.013 | 0.905 |
| arrivals historical | y1 | 0.012 | 1.000 |
| arrivals historical | y2 | 0.032 | 0.311 |
| full replay | y1 | 0.016 | 0.619 |
| full replay | y2 | 0.028 | 0.175 |

**Importance scores (shares, sum to 1):**

| Output | Arrivals | Service | Logic |
|---|---|---|---|
| y1 | 0.15 | 0.34 | 0.51 |
| y2 | 0.04 | 0.01 | 0.95 |
