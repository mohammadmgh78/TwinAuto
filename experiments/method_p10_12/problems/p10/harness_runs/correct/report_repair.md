## Validation results (harness_correct)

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
| all simulated | y1 | 0.026 | 0.040 | 0.489 | 0.52 |
| all simulated | y2 | 0.035 | 0.045 | 0.378 | 0.53 |
| all simulated | y3 | 0.017 | 0.037 | 1.000 | 0.49 |
| all simulated | y4 | 0.022 | 0.044 | 1.000 | 0.52 |
| arrivals sim, service hist | y1 | 0.016 | 0.047 | 0.711 | 0.50 |
| arrivals sim, service hist | y2 | 0.022 | 0.038 | 0.378 | 0.52 |
| arrivals sim, service hist | y3 | 0.011 | 0.040 | 1.000 | 0.50 |
| arrivals sim, service hist | y4 | 0.013 | 0.044 | 1.000 | 0.51 |
| arrivals hist, service sim | y1 | 0.035 | 0.044 | 0.408 | 0.54 |
| arrivals hist, service sim | y2 | 0.035 | 0.043 | 0.378 | 0.53 |
| arrivals hist, service sim | y3 | 0.013 | 0.037 | 1.000 | 0.49 |
| arrivals hist, service sim | y4 | 0.017 | 0.045 | 1.000 | 0.51 |

Mean PIT: about 0.5 if the model is right; above 0.5, the model underpredicts that output; below 0.5, it overpredicts.

**Importance scores** (shares, sum to 1; read with the W values):

| Output | Arrivals | Service | Logic |
|---|---|---|---|
| y1 | 0.00 | 0.07 | 0.93 |
| y2 | 0.01 | 0.00 | 0.99 |
| y3 | 0.01 | 0.00 | 0.99 |
| y4 | 0.02 | 0.01 | 0.97 |

### Part 3. Input streams, checked directly

Each recorded input stream is compared with what the model itself generates for it: the model was run 20 times from every recorded state with all inputs simulated. Arrivals: the number per period of the day (Poisson test), the gaps between consecutive arrivals within a period and the type of the jobs; service: the requirements of the jobs each server starts, all together and by group (two-sample Kolmogorov-Smirnov). p-values are Holm-adjusted across all streams. The logic does not enter this part, so it can be read even when Part 1 shows mismatches.

**Arrivals per period:** 16 periods, 0 rejected.

**arrivals: type:** recorded shares {'A': np.float64(0.387), 'B': np.float64(0.4), 'C': np.float64(0.214)}, model {'A': np.float64(0.382), 'B': np.float64(0.404), 'C': np.float64(0.214)}; chi-square p-value (Holm) 1.000.

| Stream | Recorded | Model | Mean (recorded / model) | 10th percentile | Median | 90th percentile | KS D | p-value (Holm) |
|---|---|---|---|---|---|---|---|---|
| arrivals: gap between consecutive arrivals in a period (min) | 1018 | 20165 | 4.144 / 4.299 | 0.444 / 0.453 | 3.057 / 2.98 | 9.375 / 9.926 | 0.0231 | 1.000 |
| service, technician 1 | 533 | 10088 | 7.67 / 7.68 | 3.363 / 3.475 | 6.768 / 6.767 | 13.09 / 13.007 | 0.0298 | 1.000 |
| service, technician 1, type A | 377 | 7008 | 8.43 / 8.508 | 4.159 / 4.14 | 7.562 / 7.602 | 14.262 / 13.986 | 0.0287 | 1.000 |
| service, technician 1, type C | 156 | 3080 | 5.835 / 5.795 | 2.632 / 2.632 | 5.088 / 5.075 | 9.994 / 9.655 | 0.0432 | 1.000 |
| service, technician 2 | 401 | 8142 | 10.699 / 10.865 | 4.509 / 4.644 | 9.296 / 9.664 | 17.94 / 18.416 | 0.047 | 1.000 |
| service, technician 2, type B | 322 | 6695 | 11.978 / 12.012 | 6.125 / 6.002 | 11.103 / 10.76 | 18.901 / 19.454 | 0.0408 | 1.000 |
| service, technician 2, type C | 79 | 1447 | 5.485 / 5.559 | 3.226 / 3.136 | 4.862 / 5.165 | 8.404 / 8.431 | 0.0788 | 1.000 |
| service, technician 3 | 311 | 5914 | 14.946 / 14.567 | 4.054 / 4.083 | 9.255 / 8.897 | 34.063 / 31.348 | 0.0462 | 1.000 |
| service, technician 3, type A | 107 | 2254 | 7.95 / 8.036 | 4.022 / 4.197 | 7.569 / 7.239 | 12.672 / 12.719 | 0.0711 | 1.000 |
| service, technician 3, type B | 171 | 2970 | 20.912 / 21.323 | 4.723 / 4.543 | 15.23 / 14.663 | 44.035 / 45.369 | 0.0376 | 1.000 |
| service, technician 3, type C | 33 | 690 | 6.721 / 6.819 | 3.401 / 2.95 | 5.331 / 5.995 | 11.662 / 11.72 | 0.1319 | 1.000 |

