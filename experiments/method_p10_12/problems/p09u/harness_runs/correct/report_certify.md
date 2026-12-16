## Validation results (harness_correct_heldout)

Data: days 16–30 (held out).

### Part 1. Logic: step replay

Every instant with a real event was replayed: the simulator was started in the recorded state just before it, with the recorded inputs, and run to the next recorded event. Steps: 7704; steps with a mismatch: 0.

| Component | Checked | Mismatches |
|---|---|---|
| C1 start or wait | 4795 | 0 |
| C2 which caller | 3859 | 0 |
| C3 which server | 3859 | 0 |
| timing | 7704 (steps) | 0 |
| state bookkeeping | 7704 (steps) | 0 |

C1 counts decisions: a server free at the instant (after the completions at it) while one of the callers it can serve waits at its station, not taken by another server at that instant (callers arriving at the instant included). C2 and C3 count the real starts. Timing and bookkeeping are checked only in steps where every decision matched.

### Part 2. Input models: subtrace-conditional

Test: univariate W1. Data: days 16–30 (held out), 240 periods. Runs per period and configuration: 50. p-values: calibrated null from 20 refits of fit.py; Holm-adjusted across the tested configurations for each output.

W measures how far the PIT values are from uniform. Compare it with "95% if correct", the value W stays below 95% of the time when the model is right.

| Configuration | Output | W | 95% if correct | p-value (Holm) | Mean PIT |
|---|---|---|---|---|---|
| all simulated | y1 | 0.008 | 0.042 | 1.000 | 0.50 |
| all simulated | y2 | 0.017 | 0.050 | 1.000 | 0.49 |
| all simulated | y3 | 0.015 | 0.041 | 1.000 | 0.49 |
| all simulated | y4 | 0.016 | 0.049 | 1.000 | 0.49 |
| arrivals sim, service hist | y1 | 0.017 | 0.044 | 1.000 | 0.49 |
| arrivals sim, service hist | y2 | 0.019 | 0.039 | 1.000 | 0.51 |
| arrivals sim, service hist | y3 | 0.016 | 0.041 | 1.000 | 0.49 |
| arrivals sim, service hist | y4 | 0.021 | 0.047 | 1.000 | 0.48 |
| arrivals hist, service sim | y1 | 0.013 | 0.048 | 1.000 | 0.51 |
| arrivals hist, service sim | y2 | 0.020 | 0.039 | 1.000 | 0.48 |
| arrivals hist, service sim | y3 | 0.011 | 0.042 | 1.000 | 0.49 |
| arrivals hist, service sim | y4 | 0.015 | 0.047 | 1.000 | 0.51 |

Mean PIT: about 0.5 if the model is right; above 0.5, the model underpredicts that output; below 0.5, it overpredicts.

**Importance scores** (shares, sum to 1; read with the W values):

| Output | Arrivals | Service | Logic |
|---|---|---|---|
| y1 | 0.03 | 0.06 | 0.91 |
| y2 | 0.00 | 0.01 | 0.99 |
| y3 | 0.06 | 0.00 | 0.94 |
| y4 | 0.01 | 0.04 | 0.95 |

### Part 3. Input streams, checked directly

Each recorded input stream is compared with what the model itself generates for it: the model was run 20 times from every recorded state with all inputs simulated. Arrivals: the number per period of the day (Poisson test), the gaps between consecutive arrivals within a period; service: the requirements of the callers each server starts, all together and by group (two-sample Kolmogorov-Smirnov). p-values are Holm-adjusted across all streams. The logic does not enter this part, so it can be read even when Part 1 shows mismatches.

**Arrivals per period:** 16 periods, 1 rejected: arrivals, period 5 recorded 0.7089/min, model 0.588/min (p 0.026).

| Stream | Recorded | Model | Mean (recorded / model) | 10th percentile | Median | 90th percentile | KS D | p-value (Holm) |
|---|---|---|---|---|---|---|---|---|
| arrivals: gap between consecutive arrivals in a period (min) | 3620 | 74165 | 1.717 / 1.684 | 0.18 / 0.168 | 1.15 / 1.116 | 4.026 / 3.905 | 0.0221 | 1.000 |
| service, agent 1 | 1803 | 36848 | 3.016 / 2.946 | 1.486 / 1.424 | 2.656 / 2.637 | 5.075 / 4.834 | 0.0333 | 0.781 |
| service, agent 2 | 1564 | 31643 | 2.987 / 2.958 | 1.41 / 1.431 | 2.647 / 2.649 | 4.786 / 4.878 | 0.0192 | 1.000 |
| service, agent 3 | 492 | 10384 | 5.98 / 5.812 | 2.91 / 2.86 | 5.46 / 5.224 | 9.412 / 9.523 | 0.0424 | 1.000 |

