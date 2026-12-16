## Validation results (harness_input_only)

Data: days 1–15.

### Part 1. Logic: step replay

Every instant with a real event was replayed: the simulator was started in the recorded state just before it, with the recorded inputs, and run to the next recorded event. Steps: 2518; steps with a mismatch: 0.

| Component | Checked | Mismatches |
|---|---|---|
| C1 start or wait | 1523 | 0 |
| C2 which job | 1245 | 0 |
| C3 which server | 1245 | 0 |
| timing | 2518 (steps) | 0 |
| state bookkeeping | 2518 (steps) | 0 |

C1 counts decisions: a server free at the instant (after the completions at it) while one of the jobs it can serve waits at its station, not taken by another server at that instant (jobs arriving at the instant included). C2 and C3 count the real starts. Timing and bookkeeping are checked only in steps where every decision matched.

### Part 2. Input models: subtrace-conditional

Test: univariate W1. Data: days 1–15, 240 periods. Runs per period and configuration: 50. p-values: calibrated null from 20 refits of fit.py; Holm-adjusted across the tested configurations for each output.

W measures how far the PIT values are from uniform. Compare it with "95% if correct", the value W stays below 95% of the time when the model is right.

| Configuration | Output | W | 95% if correct | p-value (Holm) | Mean PIT |
|---|---|---|---|---|---|
| all simulated | y1 | 0.026 | 0.039 | 0.464 | 0.52 |
| all simulated | y2 | 0.043 | 0.038 | **0.040** | 0.46 |
| all simulated | y3 | 0.017 | 0.037 | 0.969 | 0.49 |
| all simulated | y4 | 0.019 | 0.044 | 1.000 | 0.52 |
| arrivals sim, service hist | y1 | 0.027 | 0.039 | 0.464 | 0.49 |
| arrivals sim, service hist | y2 | 0.021 | 0.035 | 0.361 | 0.52 |
| arrivals sim, service hist | y3 | 0.019 | 0.038 | 0.969 | 0.49 |
| arrivals sim, service hist | y4 | 0.014 | 0.041 | 1.000 | 0.51 |
| arrivals hist, service sim | y1 | 0.035 | 0.036 | 0.180 | 0.53 |
| arrivals hist, service sim | y2 | 0.075 | 0.039 | **0.003** | 0.42 |
| arrivals hist, service sim | y3 | 0.024 | 0.038 | 0.704 | 0.52 |
| arrivals hist, service sim | y4 | 0.025 | 0.038 | 0.752 | 0.51 |

Mean PIT: about 0.5 if the model is right; above 0.5, the model underpredicts that output; below 0.5, it overpredicts.

**Importance scores** (shares, sum to 1; read with the W values):

| Output | Arrivals | Service | Logic |
|---|---|---|---|
| y1 | 0.00 | 0.08 | 0.91 |
| y2 | 0.08 | 0.74 | 0.18 |
| y3 | 0.00 | 0.00 | 1.00 |
| y4 | 0.01 | 0.03 | 0.97 |

### Part 3. Input streams, checked directly

Each recorded input stream is compared with what the model itself generates for it: the model was run 20 times from every recorded state with all inputs simulated. Arrivals: the number per period of the day (Poisson test), the gaps between consecutive arrivals within a period and the type of the jobs; service: the requirements of the jobs each server starts, all together and by group (two-sample Kolmogorov-Smirnov). p-values are Holm-adjusted across all streams. The logic does not enter this part, so it can be read even when Part 1 shows mismatches.

**Arrivals per period:** 16 periods, 0 rejected.

**arrivals: type:** recorded shares {'A': np.float64(0.387), 'B': np.float64(0.4), 'C': np.float64(0.214)}, model {'A': np.float64(0.382), 'B': np.float64(0.406), 'C': np.float64(0.212)}; chi-square p-value (Holm) 1.000.

| Stream | Recorded | Model | Mean (recorded / model) | 10th percentile | Median | 90th percentile | KS D | p-value (Holm) |
|---|---|---|---|---|---|---|---|---|
| arrivals: gap between consecutive arrivals in a period (min) | 1018 | 20210 | 4.144 / 4.32 | 0.444 / 0.467 | 3.057 / 3.001 | 9.375 / 10.1 | 0.0222 | 1.000 |
| service, technician 1 | 533 | 10190 | 7.67 / 7.607 | 3.363 / 3.532 | 6.768 / 6.732 | 13.09 / 12.771 | 0.0403 | 1.000 |
| service, technician 1, type A | 377 | 7046 | 8.43 / 8.424 | 4.159 / 4.136 | 7.562 / 7.57 | 14.262 / 13.758 | 0.0394 | 1.000 |
| service, technician 1, type C | 156 | 3144 | 5.835 / 5.777 | 2.632 / 2.854 | 5.088 / 5.157 | 9.994 / 9.462 | 0.0615 | 1.000 |
| service, technician 2 | 401 | 7183 | 10.699 / 13.355 | 4.509 / 4.189 | 9.296 / 10.368 | 17.94 / 26.001 | 0.132 | **0.000** |
| service, technician 2, type B | 322 | 5915 | 11.978 / 14.96 | 6.125 / 5.279 | 11.103 / 12.042 | 18.901 / 28.098 | 0.1551 | **0.000** |
| service, technician 2, type C | 79 | 1268 | 5.485 / 5.87 | 3.226 / 2.802 | 4.862 / 5.234 | 8.404 / 9.525 | 0.1375 | 1.000 |
| service, technician 3 | 311 | 6831 | 14.946 / 11.61 | 4.054 / 4.125 | 9.255 / 8.966 | 34.063 / 22.09 | 0.0962 | 0.188 |
| service, technician 3, type A | 107 | 2377 | 7.95 / 8.348 | 4.022 / 4.019 | 7.569 / 7.467 | 12.672 / 13.68 | 0.0698 | 1.000 |
| service, technician 3, type B | 171 | 3715 | 20.912 / 14.836 | 4.723 / 5.133 | 15.23 / 12.223 | 44.035 / 27.65 | 0.1743 | **0.002** |
| service, technician 3, type C | 33 | 739 | 6.721 / 5.883 | 3.401 / 2.808 | 5.331 / 5.228 | 11.662 / 9.818 | 0.1597 | 1.000 |

