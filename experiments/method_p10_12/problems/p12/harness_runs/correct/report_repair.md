## Validation results (harness_correct)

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
| all simulated | y1 | 0.018 | 0.043 | 0.574 | 0.48 |
| all simulated | y2 | 0.021 | 0.045 | 0.469 | 0.51 |
| all simulated | y3 | 0.035 | 0.038 | 0.234 | 0.53 |
| all simulated | y4 | 0.013 | 0.044 | 1.000 | 0.50 |
| arrivals sim, service hist | y1 | 0.029 | 0.041 | 0.436 | 0.47 |
| arrivals sim, service hist | y2 | 0.035 | 0.037 | 0.231 | 0.47 |
| arrivals sim, service hist | y3 | 0.010 | 0.039 | 1.000 | 0.50 |
| arrivals sim, service hist | y4 | 0.020 | 0.043 | 1.000 | 0.49 |
| arrivals hist, service sim | y1 | 0.033 | 0.038 | 0.333 | 0.53 |
| arrivals hist, service sim | y2 | 0.029 | 0.046 | 0.469 | 0.53 |
| arrivals hist, service sim | y3 | 0.015 | 0.036 | 1.000 | 0.51 |
| arrivals hist, service sim | y4 | 0.012 | 0.040 | 1.000 | 0.51 |

Mean PIT: about 0.5 if the model is right; above 0.5, the model underpredicts that output; below 0.5, it overpredicts.

**Importance scores** (shares, sum to 1; read with the W values):

| Output | Arrivals | Service | Logic |
|---|---|---|---|
| y1 | 0.05 | 0.06 | 0.89 |
| y2 | 0.06 | 0.05 | 0.89 |
| y3 | 0.01 | 0.00 | 0.99 |
| y4 | 0.15 | 0.02 | 0.83 |

### Part 3. Input streams, checked directly

Each recorded input stream is compared with what the model itself generates for it: the model was run 20 times from every recorded state with all inputs simulated. Arrivals: the number per period of the day (Poisson test), the gaps between consecutive arrivals within a period and the size of the orders; service: the requirements of the orders each server starts, all together and by group (two-sample Kolmogorov-Smirnov). p-values are Holm-adjusted across all streams. The logic does not enter this part, so it can be read even when Part 1 shows mismatches.

**Arrivals per period:** 16 periods, 0 rejected.

| Stream | Recorded | Model | Mean (recorded / model) | 10th percentile | Median | 90th percentile | KS D | p-value (Holm) |
|---|---|---|---|---|---|---|---|---|
| arrivals: gap between consecutive arrivals in a period (min) | 1354 | 27122 | 3.621 / 3.652 | 0.413 / 0.382 | 2.57 / 2.533 | 8.446 / 8.494 | 0.0163 | 1.000 |
| arrivals: size | 1594 | 31907 | 3.991 / 3.994 | 2.0 / 2.0 | 4.0 / 4.0 | 6.0 / 6.0 | 0.0188 | 1.000 |
| service, picker 1 | 921 | 18361 | 4.555 / 4.578 | 2.245 / 2.319 | 4.157 / 4.209 | 7.424 / 7.376 | 0.0245 | 1.000 |
| service, picker 1, size 1-2 | 198 | 3583 | 2.504 / 2.555 | 1.464 / 1.572 | 2.393 / 2.454 | 3.635 / 3.657 | 0.0573 | 1.000 |
| service, picker 1, size 3-5 | 557 | 11428 | 4.566 / 4.483 | 2.853 / 2.809 | 4.295 / 4.265 | 6.546 / 6.46 | 0.0412 | 1.000 |
| service, picker 1, size 6+ | 166 | 3350 | 6.966 / 7.063 | 4.208 / 4.58 | 6.457 / 6.742 | 10.154 / 10.002 | 0.0766 | 1.000 |
| service, picker 2 | 658 | 13467 | 4.603 / 4.546 | 2.359 / 2.295 | 4.289 / 4.199 | 7.342 / 7.269 | 0.0334 | 1.000 |
| service, picker 2, size 1-2 | 123 | 2704 | 2.586 / 2.549 | 1.488 / 1.611 | 2.585 / 2.444 | 3.535 / 3.642 | 0.0943 | 1.000 |
| service, picker 2, size 3-5 | 413 | 8397 | 4.496 / 4.499 | 2.857 / 2.8 | 4.291 / 4.286 | 6.485 / 6.438 | 0.0228 | 1.000 |
| service, picker 2, size 6+ | 122 | 2366 | 7.0 / 6.998 | 4.67 / 4.491 | 6.745 / 6.624 | 9.714 / 9.944 | 0.062 | 1.000 |
| service, the packer | 1564 | 31466 | 2.51 / 2.511 | 1.448 / 1.442 | 2.321 / 2.34 | 3.774 / 3.781 | 0.0156 | 1.000 |

