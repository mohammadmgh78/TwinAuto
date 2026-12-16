## Validation results (harness_documents_heldout)

Data: days 16–30 (held out).

### Part 1. Logic: step replay

Every instant with a real event was replayed: the simulator was started in the recorded state just before it, with the recorded inputs, and run to the next recorded event. Steps: 2804; steps with a mismatch: 50.

| Component | Checked | Mismatches |
|---|---|---|
| C1 start or wait | 1868 | 0 |
| C2 which patient | 1868 | **50** |
| C3 which server | 1868 | 0 |
| timing | 2804 (steps) | 0 |
| state bookkeeping | 2804 (steps) | 0 |

C1 counts decisions: a server free at the instant (after the completions at it) while one of the patients it can serve waits at its station, not taken by another server at that instant (patients arriving at the instant included). C2 and C3 count the real starts. Timing and bookkeeping are checked only in steps where every decision matched.

**C2 which patient: the patient taken** when two or more could be taken, by its cls and its wait so far (steps without a timing mismatch)

| cls | Wait (min) | Real | Model |
|---|---|---|---|
| R | 0–10 | 206 | 206 |
| R | 10–20 | 90 | 90 |
| R | 20–30 | 65 | 65 |
| R | 30–40 | 49 | **27** |
| R | 40–50 | 21 | **9** |
| R | 50–60 | 10 | 0 |
| R | 60 or more | 6 | 0 |
| U | 0–10 | 171 | **183** |
| U | 10–20 | 33 | **43** |
| U | 20–30 | 2 | **6** |
| U | 30–40 | 1 | **10** |
| U | 40–50 | 2 | **11** |
| U | 50–60 | 7 | **13** |
| U | 60 or more | 1 | 1 |

Place in the station queue (by the time the patient joined it; 1 = joined first) of the patient taken:

| Place | Real | Model |
|---|---|---|
| 1 | 573 | 523 |
| 2 | 39 | 49 |
| 3 | 21 | 33 |
| 4 | 18 | 29 |
| 5 | 8 | 17 |
| 6 | 3 | 6 |
| 7 | 2 | 4 |
| 8 | 0 | 2 |
| 9 | 0 | 1 |

**Example mismatches** (time in minutes from the period start; patient ids as in events.csv)

| Component | Day | Period | Time | What differed |
|---|---|---|---|---|
| C2 which patient | 16 | 2 | 18.617 | real: doctor 3 starts patient 10; model: doctor 3 starts patient 17 |
| C2 which patient | 16 | 4 | 24.077 | real: doctor 2 starts patient 24; model: doctor 2 starts patient 28 |
| C2 which patient | 16 | 4 | 28.743 | real: doctor 2 starts patient 25; model: doctor 2 starts patient 28 |
| C2 which patient | 16 | 5 | 2.811 | real: doctor 3 starts patient 26; model: doctor 3 starts patient 28 |
| C2 which patient | 16 | 5 | 9.989 | real: doctor 2 starts patient 27; model: doctor 2 starts patient 28 |
| C2 which patient | 16 | 6 | 17.739 | real: doctor 3 starts patient 32; model: doctor 3 starts patient 38 |

### Part 2. Input models: subtrace-conditional

Test: univariate W1. Data: days 16–30 (held out), 240 periods. Runs per period and configuration: 50. p-values: calibrated null from 20 refits of fit.py; Holm-adjusted across the tested configurations for each output.

W measures how far the PIT values are from uniform. Compare it with "95% if correct", the value W stays below 95% of the time when the model is right.

| Configuration | Output | W | 95% if correct | p-value (Holm) | Mean PIT |
|---|---|---|---|---|---|
| all simulated | y1 | 0.024 | 0.041 | 0.683 | 0.52 |
| all simulated | y2 | 0.026 | 0.044 | 0.881 | 0.49 |
| all simulated | y3 | 0.032 | 0.039 | 0.248 | 0.53 |
| all simulated | y4 | 0.036 | 0.051 | 0.417 | 0.48 |
| arrivals sim, service hist | y1 | 0.041 | 0.044 | 0.219 | 0.54 |
| arrivals sim, service hist | y2 | 0.020 | 0.046 | 1.000 | 0.50 |
| arrivals sim, service hist | y3 | 0.039 | 0.040 | 0.186 | 0.54 |
| arrivals sim, service hist | y4 | 0.044 | 0.055 | 0.417 | 0.48 |
| arrivals hist, service sim | y1 | 0.014 | 0.041 | 0.728 | 0.51 |
| arrivals hist, service sim | y2 | 0.013 | 0.041 | 1.000 | 0.51 |
| arrivals hist, service sim | y3 | 0.028 | 0.038 | 0.248 | 0.52 |
| arrivals hist, service sim | y4 | 0.006 | 0.051 | 1.000 | 0.50 |

Mean PIT: about 0.5 if the model is right; above 0.5, the model underpredicts that output; below 0.5, it overpredicts.

**Importance scores** (shares, sum to 1; read with the W values):

| Output | Arrivals | Service | Logic |
|---|---|---|---|
| y1 | 0.72 | 0.10 | 0.19 |
| y2 | 0.17 | 0.00 | 0.83 |
| y3 | 0.00 | 0.00 | 1.00 |
| y4 | 0.83 | 0.04 | 0.13 |

### Part 3. Input streams, checked directly

Each recorded input stream is compared with what the model itself generates for it: the model was run 20 times from every recorded state with all inputs simulated. Arrivals: the number per period of the day (Poisson test), the gaps between consecutive arrivals within a period and the cls of the patients; service: the requirements of the patients each server starts, all together and by group (two-sample Kolmogorov-Smirnov). p-values are Holm-adjusted across all streams. The logic does not enter this part, so it can be read even when Part 1 shows mismatches.

**Arrivals per period:** 16 periods, 1 rejected: arrivals, period 13 recorded 0.1822/min, model 0.1103/min (p 0.001).

**arrivals: cls:** recorded shares {'U': np.float64(0.308), 'R': np.float64(0.692)}, model {'U': np.float64(0.282), 'R': np.float64(0.718)}; chi-square p-value (Holm) 1.000.

| Stream | Recorded | Model | Mean (recorded / model) | 10th percentile | Median | 90th percentile | KS D | p-value (Holm) |
|---|---|---|---|---|---|---|---|---|
| arrivals: gap between consecutive arrivals in a period (min) | 725 | 14992 | 3.791 / 5.039 | 0.161 / 0.574 | 1.234 / 3.66 | 10.969 / 11.649 | 0.3216 | **0.000** |
| service, the nurse | 946 | 20304 | 3.033 / 3.078 | 1.715 / 1.732 | 2.806 / 2.86 | 4.702 / 4.677 | 0.0329 | 1.000 |
| service, doctor 2 | 490 | 10514 | 10.289 / 10.342 | 4.808 / 4.78 | 8.879 / 9.051 | 16.876 / 17.696 | 0.0266 | 1.000 |
| service, doctor 2, routine | 329 | 7262 | 8.631 / 8.667 | 4.398 / 4.336 | 7.829 / 7.739 | 13.617 / 14.17 | 0.0304 | 1.000 |
| service, doctor 2, urgent | 161 | 3252 | 13.678 / 14.082 | 6.765 / 7.226 | 12.648 / 12.86 | 23.079 / 22.288 | 0.0841 | 1.000 |
| service, doctor 3 | 432 | 8904 | 10.171 / 10.459 | 4.437 / 4.823 | 8.981 / 9.165 | 18.118 / 17.756 | 0.0423 | 1.000 |
| service, doctor 3, routine | 308 | 6085 | 8.648 / 8.728 | 3.944 / 4.378 | 7.964 / 7.899 | 13.865 / 13.964 | 0.0479 | 1.000 |
| service, doctor 3, urgent | 124 | 2819 | 13.953 / 14.196 | 7.019 / 7.234 | 12.436 / 12.916 | 23.724 / 22.982 | 0.0725 | 1.000 |

