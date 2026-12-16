## Validation results (harness_logic_only)

Data: days 1–15.

### Part 1. Logic: step replay

Every instant with a real event was replayed: the simulator was started in the recorded state just before it, with the recorded inputs, and run to the next recorded event. Steps: 2518; steps with a mismatch: 271.

| Component | Checked | Mismatches |
|---|---|---|
| C1 start or wait | 1523 | **271** |
| C2 which job | 1245 | 0 |
| C3 which server | 1245 | **14** |
| timing | 2518 (steps) | 0 |
| state bookkeeping | 2518 (steps) | 0 |

C1 counts decisions: a server free at the instant (after the completions at it) while one of the jobs it can serve waits at its station, not taken by another server at that instant (jobs arriving at the instant included). C2 and C3 count the real starts. Timing and bookkeeping are checked only in steps where every decision matched.

**C1 start or wait at queue (technician 1, technician 2, technician 3): how often the free server started one of the jobs it could serve** (1523 decisions, 285 mismatches), by quantities of the deciding server and its station

| deciding server | Decisions | Real starts | Model starts | Mismatches |
|---|---|---|---|---|
| technician 1 | 570 | 533 | 570 | **37** |
| technician 2 | 498 | 401 | 498 | **97** |
| technician 3 | 455 | 311 | 448 | **151** |

| jobs it can serve waiting | Decisions | Real starts | Model starts | Mismatches |
|---|---|---|---|---|
| 1 | 999 | 941 | 992 | **65** |
| 2 | 206 | 150 | 206 | **56** |
| 3 | 130 | 72 | 130 | **58** |
| 4 | 63 | 32 | 63 | **31** |
| 5 | 44 | 18 | 44 | **26** |
| 6 | 31 | 12 | 31 | **19** |
| 7 | 22 | 10 | 22 | **12** |
| 8 | 17 | 8 | 17 | **9** |
| 9 | 8 | 2 | 8 | **6** |
| 10 or more | 3 | 0 | 3 | **3** |

| their longest wait (min) | Decisions | Real starts | Model starts | Mismatches |
|---|---|---|---|---|
| 0–1 | 713 | 695 | 713 | **18** |
| 1–2 | 48 | 41 | 48 | **7** |
| 2–3 | 44 | 41 | 44 | **3** |
| 3–4 | 62 | 57 | 61 | **6** |
| 4–5 | 40 | 35 | 40 | **5** |
| 5–6 | 42 | 34 | 41 | **9** |
| 6–7 | 37 | 35 | 37 | **2** |
| 7–8 | 27 | 19 | 26 | **9** |
| 8–9 | 43 | 37 | 42 | **7** |
| 9–10 | 27 | 20 | 26 | **8** |
| 10–11 | 27 | 22 | 27 | **5** |
| 11–12 | 21 | 14 | 21 | **7** |
| 12–13 | 20 | 11 | 20 | **9** |
| 13–14 | 27 | 17 | 27 | **10** |
| 14–15 | 22 | 11 | 22 | **11** |
| 15–16 | 22 | 14 | 21 | **9** |
| 16–17 | 7 | 5 | 7 | **2** |
| 17–18 | 13 | 8 | 13 | **5** |
| 18–19 | 20 | 11 | 20 | **9** |
| 19–20 | 15 | 7 | 14 | **9** |
| 20 or more | 246 | 111 | 246 | **135** |

| jobs waiting in queue | Decisions | Real starts | Model starts | Mismatches |
|---|---|---|---|---|
| 1 | 775 | 752 | 768 | **30** |
| 2 | 250 | 202 | 250 | **48** |
| 3 | 152 | 108 | 152 | **44** |
| 4 | 94 | 63 | 94 | **31** |
| 5 | 82 | 44 | 82 | **38** |
| 6 | 70 | 35 | 70 | **35** |
| 7 | 35 | 19 | 35 | **16** |
| 8 | 31 | 13 | 31 | **18** |
| 9 | 18 | 6 | 18 | **12** |
| 10 or more | 16 | 3 | 16 | **13** |

| free servers | Decisions | Real starts | Model starts | Mismatches |
|---|---|---|---|---|
| 1 | 752 | 637 | 752 | **115** |
| 2 | 579 | 438 | 574 | **146** |
| 3 | 192 | 170 | 190 | **24** |

| its time since its last completion (min) | Decisions | Real starts | Model starts | Mismatches |
|---|---|---|---|---|
| none today | 45 | 45 | 45 | 0 |
| 0–1 | 689 | 628 | 682 | **68** |
| 1–2 | 60 | 50 | 60 | **10** |
| 2–3 | 59 | 47 | 59 | **12** |
| 3–4 | 58 | 42 | 58 | **16** |
| 4–5 | 47 | 31 | 47 | **16** |
| 5–6 | 46 | 31 | 46 | **15** |
| 6–7 | 44 | 28 | 44 | **16** |
| 7–8 | 46 | 28 | 46 | **18** |
| 8–9 | 44 | 21 | 44 | **23** |
| 9–10 | 36 | 24 | 36 | **12** |
| 10–11 | 26 | 11 | 26 | **15** |
| 11–12 | 34 | 17 | 34 | **17** |
| 12–13 | 29 | 19 | 29 | **10** |
| 13–14 | 29 | 13 | 29 | **16** |
| 14–15 | 26 | 5 | 26 | **21** |
| 15–16 | 56 | 56 | 56 | 0 |
| 16–17 | 11 | 11 | 11 | 0 |
| 17–18 | 10 | 10 | 10 | 0 |
| 18–19 | 7 | 7 | 7 | 0 |
| 19–20 | 13 | 13 | 13 | 0 |
| 20 or more | 108 | 108 | 108 | 0 |

| its completions today | Decisions | Real starts | Model starts | Mismatches |
|---|---|---|---|---|
| 0–4 | 242 | 225 | 242 | **17** |
| 5–9 | 266 | 225 | 266 | **41** |
| 10–14 | 290 | 225 | 289 | **66** |
| 15–19 | 279 | 210 | 273 | **75** |
| 20–24 | 194 | 168 | 194 | **26** |
| 25–29 | 141 | 101 | 141 | **40** |
| 30–34 | 64 | 54 | 64 | **10** |
| 35–39 | 39 | 29 | 39 | **10** |
| 40–44 | 7 | 7 | 7 | 0 |
| 45–49 | 1 | 1 | 1 | 0 |

| length of its work spell that ended with its last completion (min) | Decisions | Real starts | Model starts | Mismatches |
|---|---|---|---|---|
| none today | 45 | 45 | 45 | 0 |
| 0–10 | 427 | 427 | 427 | 0 |
| 10–20 | 326 | 326 | 325 | **1** |
| 20–30 | 176 | 176 | 173 | **3** |
| 30–40 | 103 | 103 | 101 | **2** |
| 40–50 | 77 | 77 | 76 | **1** |
| 50–60 | 43 | 43 | 43 | 0 |
| 60–70 | 207 | 30 | 207 | **177** |
| 70–80 | 49 | 8 | 49 | **41** |
| 80–90 | 40 | 6 | 40 | **34** |
| 90–100 | 6 | 1 | 6 | **5** |
| 100–110 | 11 | 1 | 11 | **10** |
| 110–120 | 6 | 1 | 6 | **5** |
| 130–140 | 7 | 1 | 7 | **6** |

**C1 at queue by two quantities.** Of all pairs of these quantities and of generic quantities of the day so far (time since the last event of each kind; number of events of one kind since the last of another), **its time since its last completion (min)** and **length of its work spell that ended with its last completion (min)** together predict the real decisions best (96.5% on days not used to fit the cells; next: free servers and length of its work spell that ended with its last completion (min) 95.4%; length of its work spell that ended with its last completion (min) and starts by technician 1 since the last completion by technician 1 95.4%). Each cell: real starts / decisions, and model starts if different.

| its time since its last completion (min) \ length of its work spell that ended with its last completion (min) | none today | 0–10 | 10–20 | 20–30 | 30–40 | 40–50 | 50–60 | 60–70 | 70–80 | 80–90 | 90–100 | 100–110 | 110–120 | 130–140 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| none today | 45/45 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 0–1 |  | 167/167 | 183/183 (model **182**) | 120/120 (model **117**) | 70/70 (model **68**) | 56/56 (model **55**) | 32/32 | 0/42 (model **42**) | 0/7 (model **7**) | 0/6 (model **6**) | 0/2 (model **2**) | 0/1 (model **1**) | 0/1 (model **1**) | 0/2 (model **2**) |
| 1–2 |  | 29/29 | 13/13 | 5/5 | 1/1 | 2/2 |  | 0/4 (model **4**) | 0/2 (model **2**) | 0/3 (model **3**) | 0/1 (model **1**) |  |  |  |
| 2–3 |  | 22/22 | 18/18 | 5/5 | 1/1 | 1/1 |  | 0/10 (model **10**) | 0/1 (model **1**) |  |  |  | 0/1 (model **1**) |  |
| 3–4 |  | 19/19 | 13/13 | 5/5 | 3/3 | 1/1 | 1/1 | 0/10 (model **10**) | 0/2 (model **2**) | 0/3 (model **3**) |  | 0/1 (model **1**) |  |  |
| 4–5 |  | 15/15 | 9/9 | 2/2 | 3/3 | 2/2 |  | 0/8 (model **8**) | 0/1 (model **1**) | 0/3 (model **3**) | 0/1 (model **1**) | 0/1 (model **1**) |  | 0/2 (model **2**) |
| 5–6 |  | 14/14 | 10/10 | 1/1 | 3/3 | 2/2 | 1/1 | 0/11 (model **11**) | 0/1 (model **1**) | 0/1 (model **1**) |  | 0/1 (model **1**) |  | 0/1 (model **1**) |
| 6–7 |  | 15/15 | 8/8 | 3/3 |  | 1/1 | 1/1 | 0/7 (model **7**) | 0/4 (model **4**) | 0/1 (model **1**) | 0/1 (model **1**) | 0/2 (model **2**) |  | 0/1 (model **1**) |
| 7–8 |  | 11/11 | 9/9 | 8/8 |  |  |  | 0/9 (model **9**) | 0/4 (model **4**) | 0/3 (model **3**) |  | 0/1 (model **1**) | 0/1 (model **1**) |  |
| 8–9 |  | 12/12 | 4/4 | 1/1 | 2/2 | 1/1 | 1/1 | 0/13 (model **13**) | 0/9 (model **9**) | 0/1 (model **1**) |  |  |  |  |
| 9–10 |  | 13/13 | 8/8 |  | 2/2 | 1/1 |  | 0/10 (model **10**) | 0/1 (model **1**) | 0/1 (model **1**) |  |  |  |  |
| 10–11 |  | 4/4 | 4/4 | 1/1 | 2/2 |  |  | 0/12 (model **12**) | 0/1 (model **1**) | 0/1 (model **1**) |  |  | 0/1 (model **1**) |  |
| 11–12 |  | 8/8 | 3/3 | 1/1 | 3/3 | 1/1 | 1/1 | 0/9 (model **9**) | 0/3 (model **3**) | 0/4 (model **4**) |  |  | 0/1 (model **1**) |  |
| 12–13 |  | 9/9 | 5/5 | 4/4 | 1/1 |  |  | 0/7 (model **7**) | 0/1 (model **1**) |  |  | 0/2 (model **2**) |  |  |
| 13–14 |  | 6/6 | 4/4 | 1/1 | 1/1 | 1/1 |  | 0/12 (model **12**) |  | 0/3 (model **3**) |  | 0/1 (model **1**) |  |  |
| 14–15 |  | 1/1 | 1/1 | 1/1 | 2/2 |  |  | 0/13 (model **13**) | 0/4 (model **4**) | 0/4 (model **4**) |  |  |  |  |
| 15–16 |  | 11/11 | 2/2 | 2/2 | 1/1 |  | 1/1 | 24/24 | 6/6 | 5/5 | 1/1 | 1/1 | 1/1 | 1/1 |
| 16–17 |  | 7/7 | 2/2 | 1/1 |  |  | 1/1 |  |  |  |  |  |  |  |
| 17–18 |  | 4/4 | 2/2 | 3/3 |  |  |  |  | 1/1 |  |  |  |  |  |
| 18–19 |  | 3/3 | 3/3 | 1/1 |  |  |  |  |  |  |  |  |  |  |
| 19–20 |  | 9/9 | 1/1 | 1/1 |  |  | 1/1 | 1/1 |  |  |  |  |  |  |
| 20 or more |  | 48/48 | 24/24 | 10/10 | 8/8 | 8/8 | 3/3 | 5/5 | 1/1 | 1/1 |  |  |  |  |

**Example mismatches** (time in minutes from the period start; job ids as in events.csv)

| Component | Day | Period | Time | What differed |
|---|---|---|---|---|
| C1 start or wait | 1 | 4 | 28.175 | real: no job starts; model: technician 2 starts job 27 |
| C1 start or wait | 1 | 5 | 3.036 | real: technician 1 starts job 32; model: technician 1 starts job 32, technician 2 starts job 27 |
| C1 start or wait | 1 | 5 | 6.531 | real: no job starts; model: technician 2 starts job 27 |
| C1 start or wait | 1 | 5 | 8.518 | real: technician 1 starts job 33; model: technician 1 starts job 33, technician 2 starts job 27 |
| C1 start or wait | 1 | 5 | 12.015 | real: no job starts; model: technician 2 starts job 27 |
| C1 start or wait | 1 | 5 | 14.354 | real: no job starts; model: technician 3 starts job 28 |
| C3 which server | 1 | 14 | 15.654 | real: technician 3 starts job 79; model: technician 2 starts job 79, technician 3 starts job 78 |
| C3 which server | 3 | 6 | 10.344 | real: technician 3 starts job 34; model: technician 2 starts job 34, technician 3 starts job 35 |
| C3 which server | 4 | 5 | 3.865 | real: technician 3 starts job 24; model: technician 2 starts job 24, technician 3 starts job 26 |

### Part 2. Input models: subtrace-conditional

Test: univariate W1. Data: days 1–15, 240 periods. Runs per period and configuration: 50. p-values: calibrated null from 20 refits of fit.py; Holm-adjusted across the tested configurations for each output.

W measures how far the PIT values are from uniform. Compare it with "95% if correct", the value W stays below 95% of the time when the model is right.

| Configuration | Output | W | 95% if correct | p-value (Holm) | Mean PIT |
|---|---|---|---|---|---|
| all simulated | y1 | 0.044 | 0.043 | **0.048** | 0.54 |
| all simulated | y2 | 0.016 | 0.050 | 1.000 | 0.50 |
| all simulated | y3 | 0.025 | 0.035 | 0.479 | 0.52 |
| all simulated | y4 | 0.054 | 0.041 | **0.012** | 0.55 |
| arrivals sim, service hist | y1 | 0.048 | 0.041 | **0.048** | 0.55 |
| arrivals sim, service hist | y2 | 0.029 | 0.039 | 0.530 | 0.51 |
| arrivals sim, service hist | y3 | 0.014 | 0.036 | 0.722 | 0.49 |
| arrivals sim, service hist | y4 | 0.047 | 0.041 | **0.024** | 0.55 |
| arrivals hist, service sim | y1 | 0.048 | 0.040 | **0.048** | 0.55 |
| arrivals hist, service sim | y2 | 0.018 | 0.043 | 1.000 | 0.49 |
| arrivals hist, service sim | y3 | 0.033 | 0.038 | 0.255 | 0.53 |
| arrivals hist, service sim | y4 | 0.066 | 0.043 | **0.009** | 0.57 |

Mean PIT: about 0.5 if the model is right; above 0.5, the model underpredicts that output; below 0.5, it overpredicts.

**Importance scores** (shares, sum to 1; read with the W values):

| Output | Arrivals | Service | Logic |
|---|---|---|---|
| y1 | 0.02 | 0.00 | 0.98 |
| y2 | 0.02 | 0.19 | 0.79 |
| y3 | 0.00 | 0.03 | 0.97 |
| y4 | 0.07 | 0.01 | 0.93 |

### Part 3. Input streams, checked directly

Each recorded input stream is compared with what the model itself generates for it: the model was run 20 times from every recorded state with all inputs simulated. Arrivals: the number per period of the day (Poisson test), the gaps between consecutive arrivals within a period and the type of the jobs; service: the requirements of the jobs each server starts, all together and by group (two-sample Kolmogorov-Smirnov). p-values are Holm-adjusted across all streams. The logic does not enter this part, so it can be read even when Part 1 shows mismatches.

**Arrivals per period:** 16 periods, 0 rejected.

**arrivals: type:** recorded shares {'A': np.float64(0.387), 'B': np.float64(0.4), 'C': np.float64(0.214)}, model {'A': np.float64(0.384), 'B': np.float64(0.401), 'C': np.float64(0.215)}; chi-square p-value (Holm) 1.000.

| Stream | Recorded | Model | Mean (recorded / model) | 10th percentile | Median | 90th percentile | KS D | p-value (Holm) |
|---|---|---|---|---|---|---|---|---|
| arrivals: gap between consecutive arrivals in a period (min) | 1018 | 20514 | 4.144 / 4.261 | 0.444 / 0.448 | 3.057 / 3.002 | 9.375 / 9.892 | 0.0245 | 1.000 |
| service, technician 1 | 533 | 10369 | 7.67 / 7.632 | 3.363 / 3.454 | 6.768 / 6.723 | 13.09 / 12.962 | 0.0341 | 1.000 |
| service, technician 1, type A | 377 | 7211 | 8.43 / 8.435 | 4.159 / 4.085 | 7.562 / 7.548 | 14.262 / 13.929 | 0.0364 | 1.000 |
| service, technician 1, type C | 156 | 3158 | 5.835 / 5.798 | 2.632 / 2.723 | 5.088 / 5.115 | 9.994 / 9.851 | 0.0381 | 1.000 |
| service, technician 2 | 401 | 8597 | 10.699 / 10.864 | 4.509 / 4.614 | 9.296 / 9.755 | 17.94 / 18.415 | 0.0489 | 1.000 |
| service, technician 2, type B | 322 | 7113 | 11.978 / 11.987 | 6.125 / 5.989 | 11.103 / 10.803 | 18.901 / 19.362 | 0.0426 | 1.000 |
| service, technician 2, type C | 79 | 1484 | 5.485 / 5.48 | 3.226 / 3.177 | 4.862 / 4.957 | 8.404 / 8.518 | 0.0795 | 1.000 |
| service, technician 3 | 311 | 6300 | 14.946 / 14.887 | 4.054 / 4.055 | 9.255 / 9.157 | 34.063 / 30.778 | 0.038 | 1.000 |
| service, technician 3, type A | 107 | 2346 | 7.95 / 7.936 | 4.022 / 3.982 | 7.569 / 7.177 | 12.672 / 12.724 | 0.0743 | 1.000 |
| service, technician 3, type B | 171 | 3225 | 20.912 / 21.74 | 4.723 / 4.828 | 15.23 / 14.833 | 44.035 / 45.16 | 0.0481 | 1.000 |
| service, technician 3, type C | 33 | 729 | 6.721 / 6.943 | 3.401 / 3.101 | 5.331 / 6.1 | 11.662 / 11.861 | 0.1427 | 1.000 |

