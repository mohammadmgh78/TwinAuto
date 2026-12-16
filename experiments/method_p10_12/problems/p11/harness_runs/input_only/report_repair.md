## Validation results (harness_input_only)

Data: days 1–15.

### Part 1. Logic: step replay

Every instant with a real event was replayed: the simulator was started in the recorded state just before it, with the recorded inputs, and run to the next recorded event. Steps: 2892; steps with a mismatch: 0.

| Component | Checked | Mismatches |
|---|---|---|
| C1 start or wait | 1934 | 0 |
| C2 which patient | 1934 | 0 |
| C3 which server | 1934 | 0 |
| timing | 2892 (steps) | 0 |
| state bookkeeping | 2892 (steps) | 0 |

C1 counts decisions: a server free at the instant (after the completions at it) while one of the patients it can serve waits at its station, not taken by another server at that instant (patients arriving at the instant included). C2 and C3 count the real starts. Timing and bookkeeping are checked only in steps where every decision matched.

### Part 2. Input models: subtrace-conditional

Test: univariate W1. Data: days 1–15, 240 periods. Runs per period and configuration: 50. p-values: calibrated null from 20 refits of fit.py; Holm-adjusted across the tested configurations for each output.

W measures how far the PIT values are from uniform. Compare it with "95% if correct", the value W stays below 95% of the time when the model is right.

| Configuration | Output | W | 95% if correct | p-value (Holm) | Mean PIT |
|---|---|---|---|---|---|
| all simulated | y1 | 0.023 | 0.044 | 1.000 | 0.52 |
| all simulated | y2 | 0.017 | 0.040 | 0.839 | 0.50 |
| all simulated | y3 | 0.014 | 0.040 | 1.000 | 0.49 |
| all simulated | y4 | 0.022 | 0.048 | 0.863 | 0.49 |
| arrivals sim, service hist | y1 | 0.017 | 0.045 | 1.000 | 0.50 |
| arrivals sim, service hist | y2 | 0.020 | 0.042 | 0.839 | 0.48 |
| arrivals sim, service hist | y3 | 0.016 | 0.037 | 1.000 | 0.49 |
| arrivals sim, service hist | y4 | 0.031 | 0.053 | 0.863 | 0.47 |
| arrivals hist, service sim | y1 | 0.018 | 0.045 | 1.000 | 0.52 |
| arrivals hist, service sim | y2 | 0.040 | 0.046 | 0.294 | 0.54 |
| arrivals hist, service sim | y3 | 0.016 | 0.037 | 1.000 | 0.51 |
| arrivals hist, service sim | y4 | 0.026 | 0.043 | 0.863 | 0.53 |

Mean PIT: about 0.5 if the model is right; above 0.5, the model underpredicts that output; below 0.5, it overpredicts.

**Importance scores** (shares, sum to 1; read with the W values):

| Output | Arrivals | Service | Logic |
|---|---|---|---|
| y1 | 0.01 | 0.08 | 0.91 |
| y2 | 0.05 | 0.01 | 0.93 |
| y3 | 0.00 | 0.04 | 0.96 |
| y4 | 0.00 | 0.11 | 0.89 |

### Part 3. Input streams, checked directly

Each recorded input stream is compared with what the model itself generates for it: the model was run 20 times from every recorded state with all inputs simulated. Arrivals: the number per period of the day (Poisson test), the gaps between consecutive arrivals within a period and the cls of the patients; service: the requirements of the patients each server starts, all together and by group (two-sample Kolmogorov-Smirnov). p-values are Holm-adjusted across all streams. The logic does not enter this part, so it can be read even when Part 1 shows mismatches.

**Arrivals per period:** 16 periods, 0 rejected.

**arrivals: cls:** recorded shares {'U': np.float64(0.284), 'R': np.float64(0.716)}, model {'U': np.float64(0.281), 'R': np.float64(0.719)}; chi-square p-value (Holm) 1.000.

| Stream | Recorded | Model | Mean (recorded / model) | 10th percentile | Median | 90th percentile | KS D | p-value (Holm) |
|---|---|---|---|---|---|---|---|---|
| arrivals: gap between consecutive arrivals in a period (min) | 754 | 14734 | 3.76 / 5.073 | 0.214 / 0.583 | 1.146 / 3.595 | 10.532 / 11.809 | 0.3159 | **0.000** |
| service, the nurse | 973 | 19918 | 3.086 / 3.088 | 1.733 / 1.748 | 2.822 / 2.864 | 4.786 / 4.695 | 0.0217 | 1.000 |
| service, doctor 2 | 531 | 10753 | 9.964 / 10.184 | 4.616 / 4.735 | 8.812 / 8.928 | 16.868 / 17.019 | 0.0386 | 1.000 |
| service, doctor 2, routine | 382 | 7686 | 8.46 / 8.648 | 4.237 / 4.353 | 7.435 / 7.835 | 13.664 / 13.859 | 0.0506 | 1.000 |
| service, doctor 2, urgent | 149 | 3067 | 13.82 / 14.031 | 7.235 / 7.222 | 12.088 / 12.674 | 21.157 / 22.348 | 0.0561 | 1.000 |
| service, doctor 3 | 430 | 9243 | 10.453 / 10.179 | 4.805 / 4.552 | 9.355 / 8.94 | 17.249 / 17.376 | 0.0434 | 1.000 |
| service, doctor 3, routine | 305 | 6591 | 8.806 / 8.565 | 4.28 / 4.166 | 7.929 / 7.74 | 13.542 / 14.136 | 0.0512 | 1.000 |
| service, doctor 3, urgent | 125 | 2652 | 14.471 / 14.189 | 7.456 / 7.254 | 13.313 / 12.867 | 24.083 / 22.705 | 0.0424 | 1.000 |

