## Validation results (harness_correct_heldout)

Data: days 16–30 (held out).

### Part 1. Logic: step replay

Every instant with a real event was replayed: the simulator was started in the recorded state just before it, with the recorded inputs, and run to the next recorded event. Steps: 5212; steps with a mismatch: 0.

| Component | Checked | Mismatches |
|---|---|---|
| C1 start or wait | 6532 | 0 |
| C2 which order | 2955 | 0 |
| C3 which server | 2955 | 0 |
| timing | 5212 (steps) | 0 |
| state bookkeeping | 5212 (steps) | 0 |

C1 counts decisions: a server free at the instant (after the completions at it) while one of the orders it can serve waits at its station, not taken by another server at that instant (orders arriving at the instant included). C2 and C3 count the real starts. Timing and bookkeeping are checked only in steps where every decision matched.

### Part 2. Input models: subtrace-conditional

Test: univariate W1. Data: days 16–30 (held out), 240 periods. Runs per period and configuration: 50. p-values: calibrated null from 20 refits of fit.py; Holm-adjusted across the tested configurations for each output.

W measures how far the PIT values are from uniform. Compare it with "95% if correct", the value W stays below 95% of the time when the model is right.

| Configuration | Output | W | 95% if correct | p-value (Holm) | Mean PIT |
|---|---|---|---|---|---|
| all simulated | y1 | 0.013 | 0.035 | 1.000 | 0.49 |
| all simulated | y2 | 0.013 | 0.036 | 1.000 | 0.49 |
| all simulated | y3 | 0.017 | 0.037 | 1.000 | 0.48 |
| all simulated | y4 | 0.042 | 0.042 | 0.156 | 0.46 |
| arrivals sim, service hist | y1 | 0.025 | 0.036 | 0.668 | 0.47 |
| arrivals sim, service hist | y2 | 0.020 | 0.041 | 1.000 | 0.49 |
| arrivals sim, service hist | y3 | 0.023 | 0.039 | 0.848 | 0.48 |
| arrivals sim, service hist | y4 | 0.039 | 0.048 | 0.224 | 0.46 |
| arrivals hist, service sim | y1 | 0.013 | 0.038 | 1.000 | 0.50 |
| arrivals hist, service sim | y2 | 0.020 | 0.047 | 1.000 | 0.49 |
| arrivals hist, service sim | y3 | 0.009 | 0.037 | 1.000 | 0.50 |
| arrivals hist, service sim | y4 | 0.024 | 0.041 | 0.312 | 0.48 |

Mean PIT: about 0.5 if the model is right; above 0.5, the model underpredicts that output; below 0.5, it overpredicts.

**Importance scores** (shares, sum to 1; read with the W values):

| Output | Arrivals | Service | Logic |
|---|---|---|---|
| y1 | 0.04 | 0.03 | 0.93 |
| y2 | 0.03 | 0.01 | 0.96 |
| y3 | 0.00 | 0.00 | 0.99 |
| y4 | 0.21 | 0.01 | 0.78 |

### Part 3. Input streams, checked directly

Each recorded input stream is compared with what the model itself generates for it: the model was run 20 times from every recorded state with all inputs simulated. Arrivals: the number per period of the day (Poisson test), the gaps between consecutive arrivals within a period and the size of the orders; service: the requirements of the orders each server starts, all together and by group (two-sample Kolmogorov-Smirnov). p-values are Holm-adjusted across all streams. The logic does not enter this part, so it can be read even when Part 1 shows mismatches.

**Arrivals per period:** 16 periods, 0 rejected.

| Stream | Recorded | Model | Mean (recorded / model) | 10th percentile | Median | 90th percentile | KS D | p-value (Holm) |
|---|---|---|---|---|---|---|---|---|
| arrivals: gap between consecutive arrivals in a period (min) | 1254 | 27164 | 3.863 / 3.655 | 0.386 / 0.38 | 2.664 / 2.539 | 8.797 / 8.45 | 0.0359 | 1.000 |
| arrivals: size | 1493 | 31951 | 3.933 / 4.003 | 2.0 / 2.0 | 4.0 / 4.0 | 6.0 / 6.0 | 0.0208 | 1.000 |
| service, picker 1 | 893 | 18259 | 4.478 / 4.559 | 2.246 / 2.308 | 4.102 / 4.182 | 7.464 / 7.288 | 0.0389 | 1.000 |
| service, picker 1, size 1-2 | 185 | 3624 | 2.587 / 2.564 | 1.641 / 1.584 | 2.474 / 2.449 | 3.844 / 3.677 | 0.0428 | 1.000 |
| service, picker 1, size 3-5 | 550 | 11340 | 4.446 / 4.467 | 2.677 / 2.822 | 4.135 / 4.228 | 6.696 / 6.4 | 0.0527 | 1.000 |
| service, picker 1, size 6+ | 158 | 3295 | 6.803 / 7.071 | 4.639 / 4.655 | 6.62 / 6.76 | 9.195 / 9.926 | 0.0628 | 1.000 |
| service, picker 2 | 591 | 12560 | 4.663 / 4.567 | 2.335 / 2.319 | 4.266 / 4.165 | 7.261 / 7.293 | 0.0353 | 1.000 |
| service, picker 2, size 1-2 | 120 | 2486 | 2.621 / 2.592 | 1.638 / 1.619 | 2.635 / 2.462 | 3.579 / 3.689 | 0.0881 | 1.000 |
| service, picker 2, size 3-5 | 359 | 7794 | 4.666 / 4.476 | 2.822 / 2.845 | 4.415 / 4.226 | 6.686 / 6.377 | 0.074 | 1.000 |
| service, picker 2, size 6+ | 112 | 2280 | 6.841 / 7.03 | 4.278 / 4.582 | 6.34 / 6.709 | 10.117 / 9.885 | 0.0913 | 1.000 |
| service, the packer | 1471 | 29796 | 2.494 / 2.509 | 1.425 / 1.447 | 2.362 / 2.335 | 3.805 / 3.795 | 0.0226 | 1.000 |

