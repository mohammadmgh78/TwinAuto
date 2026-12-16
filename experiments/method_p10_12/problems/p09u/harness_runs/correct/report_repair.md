## Validation results (harness_correct)

Data: days 1–15.

### Part 1. Logic: step replay

Every instant with a real event was replayed: the simulator was started in the recorded state just before it, with the recorded inputs, and run to the next recorded event. Steps: 7872; steps with a mismatch: 0.

| Component | Checked | Mismatches |
|---|---|---|
| C1 start or wait | 4986 | 0 |
| C2 which caller | 3944 | 0 |
| C3 which server | 3944 | 0 |
| timing | 7872 (steps) | 0 |
| state bookkeeping | 7872 (steps) | 0 |

C1 counts decisions: a server free at the instant (after the completions at it) while one of the callers it can serve waits at its station, not taken by another server at that instant (callers arriving at the instant included). C2 and C3 count the real starts. Timing and bookkeeping are checked only in steps where every decision matched.

### Part 2. Input models: subtrace-conditional

Test: univariate W1. Data: days 1–15, 240 periods. Runs per period and configuration: 50. p-values: calibrated null from 20 refits of fit.py; Holm-adjusted across the tested configurations for each output.

W measures how far the PIT values are from uniform. Compare it with "95% if correct", the value W stays below 95% of the time when the model is right.

| Configuration | Output | W | 95% if correct | p-value (Holm) | Mean PIT |
|---|---|---|---|---|---|
| all simulated | y1 | 0.013 | 0.042 | 1.000 | 0.50 |
| all simulated | y2 | 0.014 | 0.046 | 1.000 | 0.50 |
| all simulated | y3 | 0.023 | 0.039 | 0.689 | 0.52 |
| all simulated | y4 | 0.013 | 0.045 | 1.000 | 0.51 |
| arrivals sim, service hist | y1 | 0.011 | 0.046 | 1.000 | 0.50 |
| arrivals sim, service hist | y2 | 0.025 | 0.041 | 0.800 | 0.48 |
| arrivals sim, service hist | y3 | 0.020 | 0.042 | 0.689 | 0.52 |
| arrivals sim, service hist | y4 | 0.014 | 0.049 | 1.000 | 0.50 |
| arrivals hist, service sim | y1 | 0.026 | 0.043 | 0.866 | 0.48 |
| arrivals hist, service sim | y2 | 0.010 | 0.040 | 1.000 | 0.50 |
| arrivals hist, service sim | y3 | 0.028 | 0.040 | 0.689 | 0.47 |
| arrivals hist, service sim | y4 | 0.020 | 0.043 | 1.000 | 0.49 |

Mean PIT: about 0.5 if the model is right; above 0.5, the model underpredicts that output; below 0.5, it overpredicts.

**Importance scores** (shares, sum to 1; read with the W values):

| Output | Arrivals | Service | Logic |
|---|---|---|---|
| y1 | 0.41 | 0.00 | 0.59 |
| y2 | 0.03 | 0.00 | 0.97 |
| y3 | 0.11 | 0.01 | 0.88 |
| y4 | 0.28 | 0.00 | 0.72 |

### Part 3. Input streams, checked directly

Each recorded input stream is compared with what the model itself generates for it: the model was run 20 times from every recorded state with all inputs simulated. Arrivals: the number per period of the day (Poisson test), the gaps between consecutive arrivals within a period; service: the requirements of the callers each server starts, all together and by group (two-sample Kolmogorov-Smirnov). p-values are Holm-adjusted across all streams. The logic does not enter this part, so it can be read even when Part 1 shows mismatches.

**Arrivals per period:** 16 periods, 0 rejected.

| Stream | Recorded | Model | Mean (recorded / model) | 10th percentile | Median | 90th percentile | KS D | p-value (Holm) |
|---|---|---|---|---|---|---|---|---|
| arrivals: gap between consecutive arrivals in a period (min) | 3705 | 73687 | 1.696 / 1.697 | 0.173 / 0.169 | 1.136 / 1.123 | 3.859 / 3.937 | 0.0095 | 1.000 |
| service, agent 1 | 1849 | 36870 | 2.963 / 2.952 | 1.444 / 1.437 | 2.618 / 2.643 | 4.872 / 4.846 | 0.0234 | 1.000 |
| service, agent 2 | 1599 | 31807 | 2.972 / 2.967 | 1.462 / 1.423 | 2.627 / 2.647 | 4.748 / 4.893 | 0.0142 | 1.000 |
| service, agent 3 | 496 | 10077 | 5.821 / 5.788 | 2.868 / 2.809 | 5.188 / 5.202 | 9.376 / 9.521 | 0.0323 | 1.000 |

