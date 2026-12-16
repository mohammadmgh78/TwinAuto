## Validation results (harness_input_only)

Data: days 1–15.

### Part 1. Logic: step replay

Every instant with a real event was replayed: the simulator was started in the recorded state just before it, with the recorded inputs, and run to the next recorded event. Steps: 5464; steps with a mismatch: 0.

| Component | Checked | Mismatches |
|---|---|---|
| C1 start or wait | 6772 | 0 |
| C2 which order | 3143 | 0 |
| C3 which server | 3143 | 0 |
| timing | 5464 (steps) | 0 |
| state bookkeeping | 5464 (steps) | 0 |

C1 counts decisions: a server free at the instant (after the completions at it) while one of the orders it can serve waits at its station, not taken by another server at that instant (orders arriving at the instant included). C2 and C3 count the real starts. Timing and bookkeeping are checked only in steps where every decision matched.

### Part 2. Input models: subtrace-conditional

Test: univariate W1. Data: days 1–15, 240 periods. Runs per period and configuration: 50. p-values: calibrated null from 20 refits of fit.py; Holm-adjusted across the tested configurations for each output.

W measures how far the PIT values are from uniform. Compare it with "95% if correct", the value W stays below 95% of the time when the model is right.

| Configuration | Output | W | 95% if correct | p-value (Holm) | Mean PIT |
|---|---|---|---|---|---|
| all simulated | y1 | 0.015 | 0.038 | 0.694 | 0.48 |
| all simulated | y2 | 0.022 | 0.041 | 0.434 | 0.52 |
| all simulated | y3 | 0.017 | 0.036 | 1.000 | 0.51 |
| all simulated | y4 | 0.016 | 0.042 | 1.000 | 0.50 |
| arrivals sim, service hist | y1 | 0.029 | 0.039 | 0.459 | 0.47 |
| arrivals sim, service hist | y2 | 0.033 | 0.037 | 0.222 | 0.47 |
| arrivals sim, service hist | y3 | 0.014 | 0.036 | 1.000 | 0.50 |
| arrivals sim, service hist | y4 | 0.018 | 0.047 | 1.000 | 0.51 |
| arrivals hist, service sim | y1 | 0.031 | 0.041 | 0.459 | 0.53 |
| arrivals hist, service sim | y2 | 0.031 | 0.051 | 0.434 | 0.53 |
| arrivals hist, service sim | y3 | 0.021 | 0.039 | 1.000 | 0.52 |
| arrivals hist, service sim | y4 | 0.019 | 0.041 | 1.000 | 0.51 |

Mean PIT: about 0.5 if the model is right; above 0.5, the model underpredicts that output; below 0.5, it overpredicts.

**Importance scores** (shares, sum to 1; read with the W values):

| Output | Arrivals | Service | Logic |
|---|---|---|---|
| y1 | 0.01 | 0.13 | 0.86 |
| y2 | 0.04 | 0.04 | 0.92 |
| y3 | 0.07 | 0.00 | 0.93 |
| y4 | 0.12 | 0.00 | 0.88 |

### Part 3. Input streams, checked directly

Each recorded input stream is compared with what the model itself generates for it: the model was run 20 times from every recorded state with all inputs simulated. Arrivals: the number per period of the day (Poisson test), the gaps between consecutive arrivals within a period and the size of the orders; service: the requirements of the orders each server starts, all together and by group (two-sample Kolmogorov-Smirnov). p-values are Holm-adjusted across all streams. The logic does not enter this part, so it can be read even when Part 1 shows mismatches.

**Arrivals per period:** 16 periods, 0 rejected.

| Stream | Recorded | Model | Mean (recorded / model) | 10th percentile | Median | 90th percentile | KS D | p-value (Holm) |
|---|---|---|---|---|---|---|---|---|
| arrivals: gap between consecutive arrivals in a period (min) | 1354 | 27098 | 3.621 / 3.663 | 0.413 / 0.383 | 2.57 / 2.55 | 8.446 / 8.478 | 0.019 | 1.000 |
| arrivals: size | 1594 | 31886 | 3.991 / 4.01 | 2.0 / 2.0 | 4.0 / 4.0 | 6.0 / 6.0 | 0.0126 | 1.000 |
| service, picker 1 | 921 | 18271 | 4.555 / 4.58 | 2.245 / 2.32 | 4.157 / 4.127 | 7.424 / 7.422 | 0.026 | 1.000 |
| service, picker 1, size 1-2 | 198 | 3567 | 2.504 / 4.579 | 1.464 / 2.346 | 2.393 / 4.116 | 3.635 / 7.609 | 0.5569 | **0.000** |
| service, picker 1, size 3-5 | 557 | 11409 | 4.566 / 4.596 | 2.853 / 2.317 | 4.295 / 4.132 | 6.546 / 7.458 | 0.1263 | **0.000** |
| service, picker 1, size 6+ | 166 | 3295 | 6.966 / 4.527 | 4.208 / 2.303 | 6.457 / 4.117 | 10.154 / 7.196 | 0.4874 | **0.000** |
| service, picker 2 | 658 | 13397 | 4.603 / 4.595 | 2.359 / 2.346 | 4.289 / 4.156 | 7.342 / 7.379 | 0.0365 | 1.000 |
| service, picker 2, size 1-2 | 123 | 2705 | 2.586 / 4.607 | 1.488 / 2.346 | 2.585 / 4.197 | 3.535 / 7.497 | 0.5719 | **0.000** |
| service, picker 2, size 3-5 | 413 | 8337 | 4.496 / 4.589 | 2.857 / 2.351 | 4.291 / 4.138 | 6.485 / 7.34 | 0.1121 | **0.002** |
| service, picker 2, size 6+ | 122 | 2355 | 7.0 / 4.602 | 4.67 / 2.325 | 6.745 / 4.178 | 9.714 / 7.368 | 0.5162 | **0.000** |
| service, the packer | 1564 | 31444 | 2.51 / 2.516 | 1.448 / 1.448 | 2.321 / 2.345 | 3.774 / 3.798 | 0.0156 | 1.000 |

