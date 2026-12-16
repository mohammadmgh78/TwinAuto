## Validation results (harness_documents_heldout)

Data: days 16–30 (held out).

### Part 1. Logic: step replay

Every instant with a real event was replayed: the simulator was started in the recorded state just before it, with the recorded inputs, and run to the next recorded event. Steps: 2531; steps with a mismatch: 200.

| Component | Checked | Mismatches |
|---|---|---|
| C1 start or wait | 1493 | **200** |
| C2 which job | 1250 | 0 |
| C3 which server | 1250 | **17** |
| timing | 2531 (steps) | 0 |
| state bookkeeping | 2531 (steps) | 0 |

C1 counts decisions: a server free at the instant (after the completions at it) while one of the jobs it can serve waits at its station, not taken by another server at that instant (jobs arriving at the instant included). C2 and C3 count the real starts. Timing and bookkeeping are checked only in steps where every decision matched.

**C1 start or wait at queue (technician 1, technician 2, technician 3): how often the free server started one of the jobs it could serve** (1493 decisions, 242 mismatches), by quantities of the deciding server and its station

| deciding server | Decisions | Real starts | Model starts | Mismatches |
|---|---|---|---|---|
| technician 1 | 615 | 550 | 615 | **65** |
| technician 2 | 449 | 382 | 449 | **67** |
| technician 3 | 429 | 318 | 420 | **110** |

| jobs it can serve waiting | Decisions | Real starts | Model starts | Mismatches |
|---|---|---|---|---|
| 1 | 992 | 944 | 984 | **48** |
| 2 | 179 | 138 | 178 | **40** |
| 3 | 118 | 78 | 118 | **40** |
| 4 | 94 | 42 | 94 | **52** |
| 5 | 52 | 21 | 52 | **31** |
| 6 | 28 | 13 | 28 | **15** |
| 7 | 17 | 7 | 17 | **10** |
| 8 | 10 | 6 | 10 | **4** |
| 9 | 3 | 1 | 3 | **2** |

| their longest wait (min) | Decisions | Real starts | Model starts | Mismatches |
|---|---|---|---|---|
| 0–1 | 750 | 733 | 747 | **16** |
| 1–2 | 52 | 48 | 52 | **4** |
| 2–3 | 40 | 37 | 38 | **5** |
| 3–4 | 51 | 46 | 51 | **5** |
| 4–5 | 39 | 34 | 39 | **5** |
| 5–6 | 30 | 28 | 30 | **2** |
| 6–7 | 30 | 26 | 30 | **4** |
| 7–8 | 33 | 29 | 33 | **4** |
| 8–9 | 21 | 20 | 21 | **1** |
| 9–10 | 25 | 23 | 25 | **2** |
| 10–11 | 18 | 15 | 18 | **3** |
| 11–12 | 19 | 15 | 19 | **4** |
| 12–13 | 22 | 16 | 22 | **6** |
| 13–14 | 13 | 6 | 13 | **7** |
| 14–15 | 17 | 8 | 15 | **7** |
| 15–16 | 9 | 8 | 8 | **2** |
| 16–17 | 17 | 10 | 17 | **7** |
| 17–18 | 12 | 11 | 12 | **1** |
| 18–19 | 9 | 9 | 9 | 0 |
| 19–20 | 6 | 3 | 6 | **3** |
| 20 or more | 280 | 125 | 279 | **154** |

| jobs waiting in queue | Decisions | Real starts | Model starts | Mismatches |
|---|---|---|---|---|
| 1 | 813 | 789 | 806 | **25** |
| 2 | 211 | 168 | 209 | **41** |
| 3 | 134 | 113 | 134 | **21** |
| 4 | 99 | 69 | 99 | **30** |
| 5 | 74 | 40 | 74 | **34** |
| 6 | 56 | 27 | 56 | **29** |
| 7 | 51 | 22 | 51 | **29** |
| 8 | 32 | 12 | 32 | **20** |
| 9 | 22 | 9 | 22 | **13** |
| 10 or more | 1 | 1 | 1 | 0 |

| free servers | Decisions | Real starts | Model starts | Mismatches |
|---|---|---|---|---|
| 1 | 691 | 625 | 691 | **66** |
| 2 | 571 | 438 | 569 | **133** |
| 3 | 231 | 187 | 224 | **43** |

| its time since its last completion (min) | Decisions | Real starts | Model starts | Mismatches |
|---|---|---|---|---|
| none today | 45 | 45 | 45 | 0 |
| 0–1 | 660 | 607 | 658 | **53** |
| 1–2 | 72 | 59 | 72 | **13** |
| 2–3 | 64 | 48 | 64 | **16** |
| 3–4 | 52 | 36 | 51 | **17** |
| 4–5 | 44 | 30 | 44 | **14** |
| 5–6 | 47 | 33 | 47 | **14** |
| 6–7 | 51 | 33 | 51 | **18** |
| 7–8 | 37 | 27 | 37 | **10** |
| 8–9 | 41 | 29 | 41 | **12** |
| 9–10 | 31 | 16 | 31 | **15** |
| 10–11 | 40 | 22 | 39 | **17** |
| 11–12 | 25 | 16 | 25 | **9** |
| 12–13 | 34 | 24 | 32 | **8** |
| 13–14 | 29 | 15 | 28 | **13** |
| 14–15 | 24 | 13 | 24 | **11** |
| 15–16 | 54 | 54 | 52 | **2** |
| 16–17 | 9 | 9 | 9 | 0 |
| 17–18 | 14 | 14 | 14 | 0 |
| 18–19 | 8 | 8 | 8 | 0 |
| 19–20 | 15 | 15 | 15 | 0 |
| 20 or more | 97 | 97 | 97 | 0 |

| its completions today | Decisions | Real starts | Model starts | Mismatches |
|---|---|---|---|---|
| 0–4 | 230 | 225 | 230 | **5** |
| 5–9 | 251 | 225 | 251 | **26** |
| 10–14 | 282 | 224 | 280 | **58** |
| 15–19 | 262 | 203 | 255 | **58** |
| 20–24 | 224 | 165 | 224 | **59** |
| 25–29 | 116 | 105 | 116 | **11** |
| 30–34 | 66 | 62 | 66 | **4** |
| 35–39 | 54 | 39 | 54 | **15** |
| 40–44 | 8 | 2 | 8 | **6** |

| length of its work spell that ended with its last completion (min) | Decisions | Real starts | Model starts | Mismatches |
|---|---|---|---|---|
| none today | 45 | 45 | 45 | 0 |
| 0–10 | 464 | 464 | 462 | **2** |
| 10–20 | 332 | 332 | 332 | 0 |
| 20–30 | 127 | 127 | 127 | 0 |
| 30–40 | 103 | 103 | 103 | 0 |
| 40–50 | 74 | 74 | 74 | 0 |
| 50–60 | 57 | 57 | 57 | 0 |
| 60–70 | 227 | 37 | 220 | **187** |
| 70–80 | 35 | 7 | 35 | **28** |
| 80–90 | 17 | 2 | 17 | **15** |
| 90–100 | 12 | 2 | 12 | **10** |

**C1 at queue by two quantities.** Of all pairs of these quantities and of generic quantities of the day so far (time since the last event of each kind; number of events of one kind since the last of another), **its time since its last completion (min)** and **length of its work spell that ended with its last completion (min)** together predict the real decisions best (97.3% on days not used to fit the cells; next: length of its work spell that ended with its last completion (min) and starts by technician 2 since the last completion by technician 1 96.0%; length of its work spell that ended with its last completion (min) and starts by technician 3 since the last arrival 96.0%). Each cell: real starts / decisions, and model starts if different.

| its time since its last completion (min) \ length of its work spell that ended with its last completion (min) | none today | 0–10 | 10–20 | 20–30 | 30–40 | 40–50 | 50–60 | 60–70 | 70–80 | 80–90 | 90–100 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| none today | 45/45 |  |  |  |  |  |  |  |  |  |  |
| 0–1 |  | 156/156 (model **155**) | 181/181 | 83/83 | 85/85 | 58/58 | 44/44 | 0/41 (model **40**) | 0/4 (model **4**) | 0/3 (model **3**) | 0/5 (model **5**) |
| 1–2 |  | 35/35 | 15/15 | 4/4 |  | 1/1 | 4/4 | 0/10 (model **10**) | 0/2 (model **2**) | 0/1 (model **1**) |  |
| 2–3 |  | 20/20 | 16/16 | 2/2 | 4/4 | 3/3 | 3/3 | 0/13 (model **13**) | 0/3 (model **3**) |  |  |
| 3–4 |  | 25/25 (model **24**) | 5/5 | 2/2 | 2/2 | 2/2 |  | 0/11 (model **11**) | 0/1 (model **1**) | 0/3 (model **3**) | 0/1 (model **1**) |
| 4–5 |  | 14/14 | 11/11 | 4/4 | 1/1 |  |  | 0/11 (model **11**) |  | 0/2 (model **2**) | 0/1 (model **1**) |
| 5–6 |  | 18/18 | 13/13 | 1/1 |  |  | 1/1 | 0/10 (model **10**) | 0/3 (model **3**) | 0/1 (model **1**) |  |
| 6–7 |  | 20/20 | 8/8 | 2/2 | 2/2 |  | 1/1 | 0/16 (model **16**) | 0/2 (model **2**) |  |  |
| 7–8 |  | 16/16 | 7/7 | 3/3 | 1/1 |  |  | 0/7 (model **7**) | 0/1 (model **1**) | 0/1 (model **1**) | 0/1 (model **1**) |
| 8–9 |  | 18/18 | 9/9 | 2/2 |  |  |  | 0/10 (model **10**) |  | 0/1 (model **1**) | 0/1 (model **1**) |
| 9–10 |  | 10/10 | 1/1 | 4/4 |  | 1/1 |  | 0/12 (model **12**) | 0/1 (model **1**) | 0/1 (model **1**) | 0/1 (model **1**) |
| 10–11 |  | 10/10 | 7/7 | 3/3 | 1/1 | 1/1 |  | 0/17 (model **16**) | 0/1 (model **1**) |  |  |
| 11–12 |  | 12/12 | 3/3 |  |  | 1/1 |  | 0/6 (model **6**) | 0/2 (model **2**) | 0/1 (model **1**) |  |
| 12–13 |  | 16/16 | 5/5 | 2/2 | 1/1 |  |  | 0/9 (model **7**) | 0/1 (model **1**) |  |  |
| 13–14 |  | 7/7 | 5/5 | 1/1 | 1/1 |  | 1/1 | 0/11 (model **10**) | 0/2 (model **2**) | 0/1 (model **1**) |  |
| 14–15 |  | 7/7 | 4/4 | 1/1 |  |  | 1/1 | 0/6 (model **6**) | 0/5 (model **5**) |  |  |
| 15–16 |  | 10/10 | 4/4 |  |  | 1/1 |  | 30/30 (model **28**) | 6/6 | 2/2 | 1/1 |
| 16–17 |  | 4/4 | 2/2 | 2/2 |  | 1/1 |  |  |  |  |  |
| 17–18 |  | 6/6 | 5/5 | 1/1 | 1/1 |  | 1/1 |  |  |  |  |
| 18–19 |  | 7/7 | 1/1 |  |  |  |  |  |  |  |  |
| 19–20 |  | 9/9 | 4/4 | 2/2 |  |  |  |  |  |  |  |
| 20 or more |  | 44/44 | 26/26 | 8/8 | 4/4 | 5/5 | 1/1 | 7/7 | 1/1 |  | 1/1 |

**Example mismatches** (time in minutes from the period start; job ids as in events.csv)

| Component | Day | Period | Time | What differed |
|---|---|---|---|---|
| C1 start or wait | 16 | 6 | 8.602 | real: no job starts; model: technician 3 starts job 33 |
| C1 start or wait | 16 | 6 | 12.583 | real: technician 1 starts job 33; model: technician 1 starts job 33, technician 3 starts job 35 |
| C1 start or wait | 16 | 6 | 13.559 | real: technician 2 starts job 36; model: technician 2 starts job 36, technician 3 starts job 35 |
| C1 start or wait | 16 | 13 | 21.144 | real: no job starts; model: technician 1 starts job 81 |
| C1 start or wait | 16 | 13 | 21.431 | real: no job starts; model: technician 1 starts job 81 |
| C1 start or wait | 16 | 13 | 22.410 | real: no job starts; model: technician 1 starts job 81, technician 3 starts job 83 |
| C3 which server | 17 | 6 | 0.246 | real: technician 3 starts job 39; model: technician 1 starts job 39, technician 3 starts job 34 |
| C3 which server | 17 | 11 | 9.821 | real: technician 3 starts job 49; model: technician 2 starts job 49, technician 3 starts job 52 |
| C3 which server | 21 | 13 | 4.382 | real: technician 2 starts job 84; model: technician 1 starts job 84, technician 2 starts job 83, technician 3 starts job 80 |

### Part 2. Input models: subtrace-conditional

Test: univariate W1. Data: days 16–30 (held out), 240 periods. Runs per period and configuration: 50. p-values: calibrated null from 20 refits of fit.py; Holm-adjusted across the tested configurations for each output.

W measures how far the PIT values are from uniform. Compare it with "95% if correct", the value W stays below 95% of the time when the model is right.

| Configuration | Output | W | 95% if correct | p-value (Holm) | Mean PIT |
|---|---|---|---|---|---|
| all simulated | y1 | 0.013 | 0.042 | 1.000 | 0.51 |
| all simulated | y2 | 0.079 | 0.036 | **0.003** | 0.42 |
| all simulated | y3 | 0.016 | 0.039 | 1.000 | 0.52 |
| all simulated | y4 | 0.025 | 0.042 | 0.617 | 0.53 |
| arrivals sim, service hist | y1 | 0.019 | 0.047 | 1.000 | 0.52 |
| arrivals sim, service hist | y2 | 0.034 | 0.044 | 0.181 | 0.47 |
| arrivals sim, service hist | y3 | 0.015 | 0.039 | 1.000 | 0.50 |
| arrivals sim, service hist | y4 | 0.036 | 0.049 | 0.617 | 0.54 |
| arrivals hist, service sim | y1 | 0.014 | 0.037 | 1.000 | 0.51 |
| arrivals hist, service sim | y2 | 0.072 | 0.036 | **0.003** | 0.43 |
| arrivals hist, service sim | y3 | 0.022 | 0.038 | 1.000 | 0.52 |
| arrivals hist, service sim | y4 | 0.026 | 0.039 | 0.617 | 0.52 |

Mean PIT: about 0.5 if the model is right; above 0.5, the model underpredicts that output; below 0.5, it overpredicts.

**Importance scores** (shares, sum to 1; read with the W values):

| Output | Arrivals | Service | Logic |
|---|---|---|---|
| y1 | 0.04 | 0.05 | 0.91 |
| y2 | 0.00 | 0.92 | 0.08 |
| y3 | 0.00 | 0.01 | 0.99 |
| y4 | 0.00 | 0.07 | 0.93 |

### Part 3. Input streams, checked directly

Each recorded input stream is compared with what the model itself generates for it: the model was run 20 times from every recorded state with all inputs simulated. Arrivals: the number per period of the day (Poisson test), the gaps between consecutive arrivals within a period and the type of the jobs; service: the requirements of the jobs each server starts, all together and by group (two-sample Kolmogorov-Smirnov). p-values are Holm-adjusted across all streams. The logic does not enter this part, so it can be read even when Part 1 shows mismatches.

**Arrivals per period:** 16 periods, 0 rejected.

**arrivals: type:** recorded shares {'A': np.float64(0.413), 'B': np.float64(0.377), 'C': np.float64(0.211)}, model {'A': np.float64(0.389), 'B': np.float64(0.397), 'C': np.float64(0.213)}; chi-square p-value (Holm) 1.000.

| Stream | Recorded | Model | Mean (recorded / model) | 10th percentile | Median | 90th percentile | KS D | p-value (Holm) |
|---|---|---|---|---|---|---|---|---|
| arrivals: gap between consecutive arrivals in a period (min) | 1025 | 20101 | 4.347 / 4.341 | 0.476 / 0.473 | 3.099 / 3.045 | 10.007 / 10.064 | 0.0237 | 1.000 |
| service, technician 1 | 550 | 10404 | 7.315 / 7.634 | 3.405 / 3.525 | 6.523 / 6.817 | 12.429 / 12.735 | 0.045 | 1.000 |
| service, technician 1, type A | 386 | 7264 | 7.894 / 8.403 | 3.932 / 4.099 | 7.152 / 7.575 | 13.22 / 13.809 | 0.064 | 1.000 |
| service, technician 1, type C | 164 | 3140 | 5.953 / 5.854 | 2.776 / 2.785 | 5.293 / 5.187 | 9.729 / 9.81 | 0.0419 | 1.000 |
| service, technician 2 | 382 | 7293 | 11.238 / 13.106 | 4.986 / 4.142 | 10.505 / 10.267 | 18.095 / 25.045 | 0.1196 | **0.002** |
| service, technician 2, type B | 310 | 6006 | 12.396 / 14.684 | 6.329 / 5.227 | 11.563 / 11.908 | 18.919 / 26.871 | 0.1438 | **0.000** |
| service, technician 2, type C | 72 | 1287 | 6.253 / 5.742 | 3.178 / 2.827 | 5.405 / 5.074 | 9.924 / 9.378 | 0.1395 | 1.000 |
| service, technician 3 | 318 | 7707 | 13.43 / 11.276 | 3.903 / 4.096 | 8.697 / 8.779 | 28.972 / 21.128 | 0.062 | 1.000 |
| service, technician 3, type A | 131 | 2977 | 7.927 / 8.418 | 3.775 / 4.121 | 6.955 / 7.485 | 12.352 / 13.745 | 0.0799 | 1.000 |
| service, technician 3, type B | 157 | 3816 | 19.471 / 14.812 | 4.54 / 5.196 | 13.518 / 11.849 | 48.178 / 27.878 | 0.1269 | 0.352 |
| service, technician 3, type C | 30 | 914 | 5.845 / 5.823 | 3.016 / 2.833 | 4.926 / 5.228 | 9.106 / 9.843 | 0.1175 | 1.000 |

