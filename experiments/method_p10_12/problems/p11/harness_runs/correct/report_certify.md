## Validation results (harness_correct_heldout)

Data: days 16–30 (held out).

### Part 1. Logic: step replay

Every instant with a real event was replayed: the simulator was started in the recorded state just before it, with the recorded inputs, and run to the next recorded event. Steps: 2804; steps with a mismatch: 0.

| Component | Checked | Mismatches |
|---|---|---|
| C1 start or wait | 1868 | 0 |
| C2 which patient | 1868 | 0 |
| C3 which server | 1868 | 0 |
| timing | 2804 (steps) | 0 |
| state bookkeeping | 2804 (steps) | 0 |

C1 counts decisions: a server free at the instant (after the completions at it) while one of the patients it can serve waits at its station, not taken by another server at that instant (patients arriving at the instant included). C2 and C3 count the real starts. Timing and bookkeeping are checked only in steps where every decision matched.

### Part 2. Input models: subtrace-conditional

Test: univariate W1. Data: days 16–30 (held out), 240 periods. Runs per period and configuration: 50. p-values: calibrated null from 20 refits of fit.py; Holm-adjusted across the tested configurations for each output.

W measures how far the PIT values are from uniform. Compare it with "95% if correct", the value W stays below 95% of the time when the model is right.

| Configuration | Output | W | 95% if correct | p-value (Holm) | Mean PIT |
|---|---|---|---|---|---|
| all simulated | y1 | 0.017 | 0.042 | 1.000 | 0.52 |
| all simulated | y2 | 0.013 | 0.039 | 1.000 | 0.51 |
| all simulated | y3 | 0.013 | 0.037 | 1.000 | 0.50 |
| all simulated | y4 | 0.012 | 0.045 | 1.000 | 0.50 |
| arrivals sim, service hist | y1 | 0.021 | 0.041 | 1.000 | 0.52 |
| arrivals sim, service hist | y2 | 0.019 | 0.040 | 1.000 | 0.51 |
| arrivals sim, service hist | y3 | 0.014 | 0.037 | 1.000 | 0.51 |
| arrivals sim, service hist | y4 | 0.017 | 0.047 | 1.000 | 0.49 |
| arrivals hist, service sim | y1 | 0.007 | 0.042 | 1.000 | 0.50 |
| arrivals hist, service sim | y2 | 0.013 | 0.040 | 1.000 | 0.50 |
| arrivals hist, service sim | y3 | 0.028 | 0.038 | 0.506 | 0.47 |
| arrivals hist, service sim | y4 | 0.011 | 0.045 | 1.000 | 0.49 |

Mean PIT: about 0.5 if the model is right; above 0.5, the model underpredicts that output; below 0.5, it overpredicts.

**Importance scores** (shares, sum to 1; read with the W values):

| Output | Arrivals | Service | Logic |
|---|---|---|---|
| y1 | 0.03 | 0.07 | 0.90 |
| y2 | 0.00 | 0.02 | 0.98 |
| y3 | 0.00 | 0.00 | 0.99 |
| y4 | 0.00 | 0.00 | 0.99 |

### Part 3. Input streams, checked directly

Each recorded input stream is compared with what the model itself generates for it: the model was run 20 times from every recorded state with all inputs simulated. Arrivals: the number per period of the day (Poisson test), the gaps between consecutive arrivals within a period and the cls of the patients; service: the requirements of the patients each server starts, all together and by group (two-sample Kolmogorov-Smirnov). p-values are Holm-adjusted across all streams. The logic does not enter this part, so it can be read even when Part 1 shows mismatches.

**Arrivals per period:** 16 periods, 1 rejected: arrivals, period 13 recorded 0.1822/min, model 0.0932/min (p 0.000).

**arrivals: cls:** recorded shares {'U': np.float64(0.308), 'R': np.float64(0.692)}, model {'U': np.float64(0.28), 'R': np.float64(0.72)}; chi-square p-value (Holm) 1.000.

| Stream | Recorded | Model | Mean (recorded / model) | 10th percentile | Median | 90th percentile | KS D | p-value (Holm) |
|---|---|---|---|---|---|---|---|---|
| arrivals: gap between consecutive arrivals in a period (min) | 725 | 14890 | 3.791 / 3.774 | 0.161 / 0.166 | 1.234 / 0.998 | 10.969 / 11.105 | 0.0242 | 1.000 |
| service, the nurse | 946 | 19075 | 3.033 / 3.082 | 1.715 / 1.744 | 2.806 / 2.869 | 4.702 / 4.688 | 0.0368 | 1.000 |
| service, doctor 2 | 490 | 9969 | 10.289 / 10.184 | 4.808 / 4.636 | 8.879 / 8.879 | 16.876 / 17.36 | 0.0264 | 1.000 |
| service, doctor 2, routine | 329 | 7152 | 8.631 / 8.62 | 4.398 / 4.305 | 7.829 / 7.68 | 13.617 / 14.047 | 0.0305 | 1.000 |
| service, doctor 2, urgent | 161 | 2817 | 13.678 / 14.156 | 6.765 / 7.34 | 12.648 / 12.877 | 23.079 / 22.653 | 0.0956 | 1.000 |
| service, doctor 3 | 432 | 8732 | 10.171 / 10.254 | 4.437 / 4.737 | 8.981 / 8.927 | 18.118 / 17.342 | 0.033 | 1.000 |
| service, doctor 3, routine | 308 | 6210 | 8.648 / 8.689 | 3.944 / 4.34 | 7.964 / 7.796 | 13.865 / 14.157 | 0.0518 | 1.000 |
| service, doctor 3, urgent | 124 | 2522 | 13.953 / 14.107 | 7.019 / 7.198 | 12.436 / 12.753 | 23.724 / 22.305 | 0.0757 | 1.000 |

