## Validation results (round 1)

Historical periods used: 240. Runs per period and configuration: 100. Typical W₁ for a correct model: about 0.02; above about 0.04 is unusual.

| Configuration | Output | W₁ | p-value (Holm) |
|---|---|---|---|
| all simulated | y1 | 0.013 | 1.000 |
| all simulated | y2 | 0.023 | 0.630 |
| service historical | y1 | 0.033 | 0.272 |
| service historical | y2 | 0.015 | 0.645 |
| arrivals historical | y1 | 0.015 | 1.000 |
| arrivals historical | y2 | 0.026 | 0.630 |
| full replay | y1 | 0.008 | 0.991 |
| full replay | y2 | 0.023 | 0.307 |

**Importance scores (shares, sum to 1):**

| Output | Arrivals | Service | Logic |
|---|---|---|---|
| y1 | 0.15 | 0.29 | 0.56 |
| y2 | 0.08 | 0.08 | 0.84 |
