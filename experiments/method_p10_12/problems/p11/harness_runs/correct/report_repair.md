## Validation results (harness_correct)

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
| all simulated | y1 | 0.018 | 0.039 | 1.000 | 0.50 |
| all simulated | y2 | 0.011 | 0.041 | 1.000 | 0.50 |
| all simulated | y3 | 0.032 | 0.040 | 0.282 | 0.53 |
| all simulated | y4 | 0.017 | 0.044 | 1.000 | 0.51 |
| arrivals sim, service hist | y1 | 0.022 | 0.044 | 1.000 | 0.52 |
| arrivals sim, service hist | y2 | 0.013 | 0.046 | 1.000 | 0.49 |
| arrivals sim, service hist | y3 | 0.034 | 0.040 | 0.282 | 0.53 |
| arrivals sim, service hist | y4 | 0.010 | 0.046 | 1.000 | 0.50 |
| arrivals hist, service sim | y1 | 0.018 | 0.043 | 1.000 | 0.51 |
| arrivals hist, service sim | y2 | 0.016 | 0.040 | 1.000 | 0.51 |
| arrivals hist, service sim | y3 | 0.016 | 0.037 | 0.622 | 0.51 |
| arrivals hist, service sim | y4 | 0.014 | 0.046 | 1.000 | 0.51 |

Mean PIT: about 0.5 if the model is right; above 0.5, the model underpredicts that output; below 0.5, it overpredicts.

**Importance scores** (shares, sum to 1; read with the W values):

| Output | Arrivals | Service | Logic |
|---|---|---|---|
| y1 | 0.15 | 0.00 | 0.85 |
| y2 | 0.18 | 0.00 | 0.82 |
| y3 | 0.02 | 0.00 | 0.98 |
| y4 | 0.00 | 0.00 | 0.99 |

### Part 3. Input streams, checked directly

Each recorded input stream is compared with what the model itself generates for it: the model was run 20 times from every recorded state with all inputs simulated. Arrivals: the number per period of the day (Poisson test), the gaps between consecutive arrivals within a period and the cls of the patients; service: the requirements of the patients each server starts, all together and by group (two-sample Kolmogorov-Smirnov). p-values are Holm-adjusted across all streams. The logic does not enter this part, so it can be read even when Part 1 shows mismatches.

**Arrivals per period:** 16 periods, 0 rejected.

**arrivals: cls:** recorded shares {'U': np.float64(0.284), 'R': np.float64(0.716)}, model {'U': np.float64(0.288), 'R': np.float64(0.712)}; chi-square p-value (Holm) 1.000.

| Stream | Recorded | Model | Mean (recorded / model) | 10th percentile | Median | 90th percentile | KS D | p-value (Holm) |
|---|---|---|---|---|---|---|---|---|
| arrivals: gap between consecutive arrivals in a period (min) | 754 | 15140 | 3.76 / 3.724 | 0.214 / 0.178 | 1.146 / 0.999 | 10.532 / 10.924 | 0.038 | 1.000 |
| service, the nurse | 973 | 19189 | 3.086 / 3.092 | 1.733 / 1.744 | 2.822 / 2.873 | 4.786 / 4.716 | 0.021 | 1.000 |
| service, doctor 2 | 531 | 10133 | 9.964 / 10.18 | 4.616 / 4.586 | 8.812 / 8.976 | 16.868 / 17.226 | 0.0377 | 1.000 |
| service, doctor 2, routine | 382 | 7166 | 8.46 / 8.613 | 4.237 / 4.229 | 7.435 / 7.81 | 13.664 / 14.036 | 0.0428 | 1.000 |
| service, doctor 2, urgent | 149 | 2967 | 13.82 / 13.966 | 7.235 / 7.325 | 12.088 / 12.754 | 21.157 / 22.326 | 0.0616 | 1.000 |
| service, doctor 3 | 430 | 8939 | 10.453 / 10.209 | 4.805 / 4.702 | 9.355 / 8.862 | 17.249 / 17.415 | 0.0469 | 1.000 |
| service, doctor 3, routine | 305 | 6365 | 8.806 / 8.565 | 4.28 / 4.295 | 7.929 / 7.702 | 13.542 / 13.955 | 0.0577 | 1.000 |
| service, doctor 3, urgent | 125 | 2574 | 14.471 / 14.276 | 7.456 / 7.492 | 13.313 / 12.993 | 24.083 / 22.213 | 0.039 | 1.000 |

