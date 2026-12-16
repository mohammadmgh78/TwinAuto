## Validation results (harness_logic_only)

Data: days 1–15.

### Part 1. Logic: step replay

Every instant with a real event was replayed: the simulator was started in the recorded state just before it, with the recorded inputs, and run to the next recorded event. Steps: 2892; steps with a mismatch: 119.

| Component | Checked | Mismatches |
|---|---|---|
| C1 start or wait | 1934 | 0 |
| C2 which patient | 1934 | **119** |
| C3 which server | 1934 | 0 |
| timing | 2892 (steps) | 0 |
| state bookkeeping | 2892 (steps) | 0 |

C1 counts decisions: a server free at the instant (after the completions at it) while one of the patients it can serve waits at its station, not taken by another server at that instant (patients arriving at the instant included). C2 and C3 count the real starts. Timing and bookkeeping are checked only in steps where every decision matched.

**C2 which patient: the patient taken** when two or more could be taken, by its cls and its wait so far (steps without a timing mismatch)

| cls | Wait (min) | Real | Model |
|---|---|---|---|
| R | 0–10 | 215 | 215 |
| R | 10–20 | 102 | 102 |
| R | 20–30 | 30 | 30 |
| R | 30–40 | 68 | **23** |
| R | 40–50 | 41 | **2** |
| R | 50–60 | 20 | **3** |
| R | 60 or more | 22 | **4** |
| U | 0–10 | 135 | **151** |
| U | 10–20 | 28 | **51** |
| U | 20–30 | 9 | **31** |
| U | 30–40 | 7 | **33** |
| U | 40–50 | 16 | **34** |
| U | 50–60 | 10 | **19** |
| U | 60 or more | 7 | **12** |

Place in the station queue (by the time the patient joined it; 1 = joined first) of the patient taken:

| Place | Real | Model |
|---|---|---|
| 1 | 633 | 514 |
| 2 | 42 | 74 |
| 3 | 14 | 38 |
| 4 | 10 | 27 |
| 5 | 6 | 21 |
| 6 | 3 | 15 |
| 7 | 2 | 10 |
| 8 | 0 | 5 |
| 9 | 0 | 3 |
| 10 or later | 0 | 3 |

**Example mismatches** (time in minutes from the period start; patient ids as in events.csv)

| Component | Day | Period | Time | What differed |
|---|---|---|---|---|
| C2 which patient | 1 | 13 | 14.454 | real: doctor 3 starts patient 49; model: doctor 3 starts patient 56 |
| C2 which patient | 1 | 13 | 21.233 | real: doctor 2 starts patient 50; model: doctor 2 starts patient 56 |
| C2 which patient | 1 | 13 | 26.082 | real: doctor 3 starts patient 51; model: doctor 3 starts patient 56 |
| C2 which patient | 1 | 13 | 29.513 | real: doctor 2 starts patient 52; model: doctor 2 starts patient 56 |
| C2 which patient | 1 | 14 | 5.670 | real: doctor 3 starts patient 54; model: doctor 3 starts patient 56 |
| C2 which patient | 1 | 14 | 6.052 | real: doctor 2 starts patient 55; model: doctor 2 starts patient 56 |

### Part 2. Input models: subtrace-conditional

Test: univariate W1. Data: days 1–15, 240 periods. Runs per period and configuration: 50. p-values: calibrated null from 20 refits of fit.py; Holm-adjusted across the tested configurations for each output.

W measures how far the PIT values are from uniform. Compare it with "95% if correct", the value W stays below 95% of the time when the model is right.

| Configuration | Output | W | 95% if correct | p-value (Holm) | Mean PIT |
|---|---|---|---|---|---|
| all simulated | y1 | 0.058 | 0.039 | **0.004** | 0.56 |
| all simulated | y2 | 0.008 | 0.038 | 0.990 | 0.50 |
| all simulated | y3 | 0.061 | 0.038 | **0.006** | 0.56 |
| all simulated | y4 | 0.020 | 0.050 | 1.000 | 0.48 |
| arrivals sim, service hist | y1 | 0.066 | 0.040 | **0.004** | 0.57 |
| arrivals sim, service hist | y2 | 0.024 | 0.043 | 0.657 | 0.48 |
| arrivals sim, service hist | y3 | 0.070 | 0.038 | **0.003** | 0.57 |
| arrivals sim, service hist | y4 | 0.014 | 0.047 | 1.000 | 0.51 |
| arrivals hist, service sim | y1 | 0.087 | 0.037 | **0.003** | 0.59 |
| arrivals hist, service sim | y2 | 0.028 | 0.037 | 0.408 | 0.52 |
| arrivals hist, service sim | y3 | 0.054 | 0.037 | **0.006** | 0.55 |
| arrivals hist, service sim | y4 | 0.010 | 0.044 | 1.000 | 0.50 |

Mean PIT: about 0.5 if the model is right; above 0.5, the model underpredicts that output; below 0.5, it overpredicts.

**Importance scores** (shares, sum to 1; read with the W values):

| Output | Arrivals | Service | Logic |
|---|---|---|---|
| y1 | 0.04 | 0.00 | 0.96 |
| y2 | 0.13 | 0.19 | 0.67 |
| y3 | 0.01 | 0.00 | 0.99 |
| y4 | 0.02 | 0.00 | 0.98 |

### Part 3. Input streams, checked directly

Each recorded input stream is compared with what the model itself generates for it: the model was run 20 times from every recorded state with all inputs simulated. Arrivals: the number per period of the day (Poisson test), the gaps between consecutive arrivals within a period and the cls of the patients; service: the requirements of the patients each server starts, all together and by group (two-sample Kolmogorov-Smirnov). p-values are Holm-adjusted across all streams. The logic does not enter this part, so it can be read even when Part 1 shows mismatches.

**Arrivals per period:** 16 periods, 0 rejected.

**arrivals: cls:** recorded shares {'U': np.float64(0.284), 'R': np.float64(0.716)}, model {'U': np.float64(0.289), 'R': np.float64(0.711)}; chi-square p-value (Holm) 1.000.

| Stream | Recorded | Model | Mean (recorded / model) | 10th percentile | Median | 90th percentile | KS D | p-value (Holm) |
|---|---|---|---|---|---|---|---|---|
| arrivals: gap between consecutive arrivals in a period (min) | 754 | 14806 | 3.76 / 3.735 | 0.214 / 0.175 | 1.146 / 1.0 | 10.532 / 10.891 | 0.0366 | 1.000 |
| service, the nurse | 973 | 18907 | 3.086 / 3.099 | 1.733 / 1.755 | 2.822 / 2.879 | 4.786 / 4.73 | 0.0222 | 1.000 |
| service, doctor 2 | 531 | 9798 | 9.964 / 10.517 | 4.616 / 4.714 | 8.812 / 9.219 | 16.868 / 18.002 | 0.0562 | 1.000 |
| service, doctor 2, routine | 382 | 6437 | 8.46 / 8.598 | 4.237 / 4.249 | 7.435 / 7.779 | 13.664 / 13.985 | 0.0417 | 1.000 |
| service, doctor 2, urgent | 149 | 3361 | 13.82 / 14.191 | 7.235 / 7.365 | 12.088 / 12.877 | 21.157 / 22.626 | 0.0711 | 1.000 |
| service, doctor 3 | 430 | 8664 | 10.453 / 10.584 | 4.805 / 4.765 | 9.355 / 9.271 | 17.249 / 18.074 | 0.0379 | 1.000 |
| service, doctor 3, routine | 305 | 5647 | 8.806 / 8.65 | 4.28 / 4.282 | 7.929 / 7.796 | 13.542 / 13.994 | 0.0444 | 1.000 |
| service, doctor 3, urgent | 125 | 3017 | 14.471 / 14.204 | 7.456 / 7.41 | 13.313 / 12.892 | 24.083 / 22.249 | 0.0428 | 1.000 |

