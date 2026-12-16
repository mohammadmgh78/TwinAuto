## Validation results (harness_input_only)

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
| all simulated | y1 | 0.015 | 0.039 | 1.000 | 0.50 |
| all simulated | y2 | 0.213 | 0.043 | **0.003** | 0.29 |
| all simulated | y3 | 0.013 | 0.041 | 0.817 | 0.49 |
| all simulated | y4 | 0.017 | 0.045 | 1.000 | 0.49 |
| arrivals sim, service hist | y1 | 0.016 | 0.043 | 1.000 | 0.52 |
| arrivals sim, service hist | y2 | 0.019 | 0.042 | 0.548 | 0.49 |
| arrivals sim, service hist | y3 | 0.027 | 0.040 | 0.530 | 0.53 |
| arrivals sim, service hist | y4 | 0.013 | 0.047 | 1.000 | 0.51 |
| arrivals hist, service sim | y1 | 0.027 | 0.042 | 0.773 | 0.47 |
| arrivals hist, service sim | y2 | 0.232 | 0.039 | **0.003** | 0.27 |
| arrivals hist, service sim | y3 | 0.031 | 0.042 | 0.530 | 0.47 |
| arrivals hist, service sim | y4 | 0.031 | 0.044 | 0.611 | 0.47 |

Mean PIT: about 0.5 if the model is right; above 0.5, the model underpredicts that output; below 0.5, it overpredicts.

**Importance scores** (shares, sum to 1; read with the W values):

| Output | Arrivals | Service | Logic |
|---|---|---|---|
| y1 | 0.43 | 0.01 | 0.56 |
| y2 | 0.01 | 0.98 | 0.01 |
| y3 | 0.08 | 0.14 | 0.78 |
| y4 | 0.33 | 0.01 | 0.66 |

### Part 3. Input streams, checked directly

Each recorded input stream is compared with what the model itself generates for it: the model was run 20 times from every recorded state with all inputs simulated. Arrivals: the number per period of the day (Poisson test), the gaps between consecutive arrivals within a period; service: the requirements of the callers each server starts, all together and by group (two-sample Kolmogorov-Smirnov). p-values are Holm-adjusted across all streams. The logic does not enter this part, so it can be read even when Part 1 shows mismatches.

**Arrivals per period:** 16 periods, 0 rejected.

| Stream | Recorded | Model | Mean (recorded / model) | 10th percentile | Median | 90th percentile | KS D | p-value (Holm) |
|---|---|---|---|---|---|---|---|---|
| arrivals: gap between consecutive arrivals in a period (min) | 3705 | 74105 | 1.696 / 1.684 | 0.173 / 0.168 | 1.136 / 1.113 | 3.859 / 3.933 | 0.0128 | 1.000 |
| service, agent 1 | 1849 | 33671 | 2.963 / 3.301 | 1.444 / 1.463 | 2.618 / 2.876 | 4.872 / 5.644 | 0.077 | **0.000** |
| service, agent 2 | 1599 | 29673 | 2.972 / 3.308 | 1.462 / 1.461 | 2.627 / 2.874 | 4.748 / 5.684 | 0.0764 | **0.000** |
| service, agent 3 | 496 | 16317 | 5.821 / 3.295 | 2.868 / 1.479 | 5.188 / 2.883 | 9.376 / 5.64 | 0.4551 | **0.000** |

