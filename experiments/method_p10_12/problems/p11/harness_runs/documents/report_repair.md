## Validation results (harness_documents)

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
| all simulated | y1 | 0.057 | 0.039 | **0.010** | 0.56 |
| all simulated | y2 | 0.017 | 0.040 | 0.617 | 0.50 |
| all simulated | y3 | 0.055 | 0.036 | **0.018** | 0.55 |
| all simulated | y4 | 0.019 | 0.046 | 1.000 | 0.48 |
| arrivals sim, service hist | y1 | 0.061 | 0.047 | **0.010** | 0.56 |
| arrivals sim, service hist | y2 | 0.053 | 0.045 | **0.045** | 0.45 |
| arrivals sim, service hist | y3 | 0.034 | 0.039 | 0.178 | 0.51 |
| arrivals sim, service hist | y4 | 0.027 | 0.055 | 1.000 | 0.49 |
| arrivals hist, service sim | y1 | 0.056 | 0.037 | **0.009** | 0.56 |
| arrivals hist, service sim | y2 | 0.025 | 0.039 | 0.543 | 0.52 |
| arrivals hist, service sim | y3 | 0.033 | 0.037 | 0.178 | 0.52 |
| arrivals hist, service sim | y4 | 0.009 | 0.040 | 1.000 | 0.50 |

Mean PIT: about 0.5 if the model is right; above 0.5, the model underpredicts that output; below 0.5, it overpredicts.

**Importance scores** (shares, sum to 1; read with the W values):

| Output | Arrivals | Service | Logic |
|---|---|---|---|
| y1 | 0.08 | 0.00 | 0.92 |
| y2 | 0.04 | 0.36 | 0.60 |
| y3 | 0.00 | 0.00 | 1.00 |
| y4 | 0.79 | 0.04 | 0.17 |

### Part 3. Input streams, checked directly

Each recorded input stream is compared with what the model itself generates for it: the model was run 20 times from every recorded state with all inputs simulated. Arrivals: the number per period of the day (Poisson test), the gaps between consecutive arrivals within a period and the cls of the patients; service: the requirements of the patients each server starts, all together and by group (two-sample Kolmogorov-Smirnov). p-values are Holm-adjusted across all streams. The logic does not enter this part, so it can be read even when Part 1 shows mismatches.

**Arrivals per period:** 16 periods, 0 rejected.

**arrivals: cls:** recorded shares {'U': np.float64(0.284), 'R': np.float64(0.716)}, model {'U': np.float64(0.282), 'R': np.float64(0.718)}; chi-square p-value (Holm) 1.000.

| Stream | Recorded | Model | Mean (recorded / model) | 10th percentile | Median | 90th percentile | KS D | p-value (Holm) |
|---|---|---|---|---|---|---|---|---|
| arrivals: gap between consecutive arrivals in a period (min) | 754 | 14916 | 3.76 / 5.023 | 0.214 / 0.556 | 1.146 / 3.569 | 10.532 / 11.552 | 0.3114 | **0.000** |
| service, the nurse | 973 | 20106 | 3.086 / 3.092 | 1.733 / 1.735 | 2.822 / 2.872 | 4.786 / 4.704 | 0.0212 | 1.000 |
| service, doctor 2 | 531 | 10405 | 9.964 / 10.515 | 4.616 / 4.745 | 8.812 / 9.161 | 16.868 / 17.958 | 0.0541 | 1.000 |
| service, doctor 2, routine | 382 | 6862 | 8.46 / 8.578 | 4.237 / 4.308 | 7.435 / 7.737 | 13.664 / 14.008 | 0.0384 | 1.000 |
| service, doctor 2, urgent | 149 | 3543 | 13.82 / 14.266 | 7.235 / 7.249 | 12.088 / 12.828 | 21.157 / 22.883 | 0.0685 | 1.000 |
| service, doctor 3 | 430 | 9048 | 10.453 / 10.545 | 4.805 / 4.707 | 9.355 / 9.302 | 17.249 / 18.013 | 0.0329 | 1.000 |
| service, doctor 3, routine | 305 | 5941 | 8.806 / 8.591 | 4.28 / 4.234 | 7.929 / 7.798 | 13.542 / 14.019 | 0.0446 | 1.000 |
| service, doctor 3, urgent | 125 | 3107 | 14.471 / 14.279 | 7.456 / 7.265 | 13.313 / 12.771 | 24.083 / 22.985 | 0.044 | 1.000 |

