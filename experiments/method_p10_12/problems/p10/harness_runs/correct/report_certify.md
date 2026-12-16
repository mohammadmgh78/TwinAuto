## Validation results (harness_correct_heldout)

Data: days 16–30 (held out).

### Part 1. Logic: step replay

Every instant with a real event was replayed: the simulator was started in the recorded state just before it, with the recorded inputs, and run to the next recorded event. Steps: 2531; steps with a mismatch: 0.

| Component | Checked | Mismatches |
|---|---|---|
| C1 start or wait | 1493 | 0 |
| C2 which job | 1250 | 0 |
| C3 which server | 1250 | 0 |
| timing | 2531 (steps) | 0 |
| state bookkeeping | 2531 (steps) | 0 |

C1 counts decisions: a server free at the instant (after the completions at it) while one of the jobs it can serve waits at its station, not taken by another server at that instant (jobs arriving at the instant included). C2 and C3 count the real starts. Timing and bookkeeping are checked only in steps where every decision matched.

### Part 2. Input models: subtrace-conditional

Test: univariate W1. Data: days 16–30 (held out), 240 periods. Runs per period and configuration: 50. p-values: calibrated null from 20 refits of fit.py; Holm-adjusted across the tested configurations for each output.

W measures how far the PIT values are from uniform. Compare it with "95% if correct", the value W stays below 95% of the time when the model is right.

| Configuration | Output | W | 95% if correct | p-value (Holm) | Mean PIT |
|---|---|---|---|---|---|
| all simulated | y1 | 0.028 | 0.041 | 0.704 | 0.49 |
| all simulated | y2 | 0.010 | 0.056 | 1.000 | 0.51 |
| all simulated | y3 | 0.012 | 0.038 | 1.000 | 0.51 |
| all simulated | y4 | 0.017 | 0.043 | 1.000 | 0.50 |
| arrivals sim, service hist | y1 | 0.022 | 0.038 | 0.704 | 0.48 |
| arrivals sim, service hist | y2 | 0.013 | 0.039 | 1.000 | 0.49 |
| arrivals sim, service hist | y3 | 0.015 | 0.038 | 1.000 | 0.50 |
| arrivals sim, service hist | y4 | 0.018 | 0.042 | 1.000 | 0.49 |
| arrivals hist, service sim | y1 | 0.022 | 0.041 | 0.704 | 0.50 |
| arrivals hist, service sim | y2 | 0.014 | 0.043 | 1.000 | 0.51 |
| arrivals hist, service sim | y3 | 0.036 | 0.037 | 0.183 | 0.47 |
| arrivals hist, service sim | y4 | 0.018 | 0.042 | 1.000 | 0.49 |

Mean PIT: about 0.5 if the model is right; above 0.5, the model underpredicts that output; below 0.5, it overpredicts.

**Importance scores** (shares, sum to 1; read with the W values):

| Output | Arrivals | Service | Logic |
|---|---|---|---|
| y1 | 0.04 | 0.00 | 0.96 |
| y2 | 0.00 | 0.12 | 0.88 |
| y3 | 0.01 | 0.00 | 0.99 |
| y4 | 0.09 | 0.00 | 0.91 |

### Part 3. Input streams, checked directly

Each recorded input stream is compared with what the model itself generates for it: the model was run 20 times from every recorded state with all inputs simulated. Arrivals: the number per period of the day (Poisson test), the gaps between consecutive arrivals within a period and the type of the jobs; service: the requirements of the jobs each server starts, all together and by group (two-sample Kolmogorov-Smirnov). p-values are Holm-adjusted across all streams. The logic does not enter this part, so it can be read even when Part 1 shows mismatches.

**Arrivals per period:** 16 periods, 1 rejected: arrivals, period 12 recorded 0.2667/min, model 0.1897/min (p 0.013).

**arrivals: type:** recorded shares {'A': np.float64(0.413), 'B': np.float64(0.377), 'C': np.float64(0.211)}, model {'A': np.float64(0.385), 'B': np.float64(0.398), 'C': np.float64(0.217)}; chi-square p-value (Holm) 1.000.

| Stream | Recorded | Model | Mean (recorded / model) | 10th percentile | Median | 90th percentile | KS D | p-value (Holm) |
|---|---|---|---|---|---|---|---|---|
| arrivals: gap between consecutive arrivals in a period (min) | 1025 | 20462 | 4.347 / 4.258 | 0.476 / 0.463 | 3.099 / 2.971 | 10.007 / 9.869 | 0.0295 | 1.000 |
| service, technician 1 | 550 | 10314 | 7.315 / 7.592 | 3.405 / 3.449 | 6.523 / 6.73 | 12.429 / 12.773 | 0.0374 | 1.000 |
| service, technician 1, type A | 386 | 7126 | 7.894 / 8.384 | 3.932 / 4.114 | 7.152 / 7.545 | 13.22 / 13.656 | 0.0581 | 1.000 |
| service, technician 1, type C | 164 | 3188 | 5.953 / 5.82 | 2.776 / 2.676 | 5.293 / 5.118 | 9.729 / 9.949 | 0.0507 | 1.000 |
| service, technician 2 | 382 | 8157 | 11.238 / 10.761 | 4.986 / 4.611 | 10.505 / 9.54 | 18.095 / 18.419 | 0.0689 | 1.000 |
| service, technician 2, type B | 310 | 6690 | 12.396 / 11.905 | 6.329 / 5.94 | 11.563 / 10.792 | 18.919 / 19.307 | 0.0752 | 1.000 |
| service, technician 2, type C | 72 | 1467 | 6.253 / 5.548 | 3.178 / 3.029 | 5.405 / 5.091 | 9.924 / 8.462 | 0.1334 | 1.000 |
| service, technician 3 | 318 | 6336 | 13.43 / 14.067 | 3.903 / 4.095 | 8.697 / 8.771 | 28.972 / 29.702 | 0.0478 | 1.000 |
| service, technician 3, type A | 131 | 2595 | 7.927 / 8.126 | 3.775 / 4.137 | 6.955 / 7.287 | 12.352 / 13.233 | 0.0599 | 1.000 |
| service, technician 3, type B | 157 | 2943 | 19.471 / 21.33 | 4.54 / 4.762 | 13.518 / 14.671 | 48.178 / 44.184 | 0.0788 | 1.000 |
| service, technician 3, type C | 30 | 798 | 5.845 / 6.599 | 3.016 / 2.966 | 4.926 / 5.845 | 9.106 / 11.299 | 0.189 | 1.000 |

