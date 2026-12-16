## Validation results (harness_documents)

Data: days 1–15.

### Part 1. Logic: step replay

Every instant with a real event was replayed: the simulator was started in the recorded state just before it, with the recorded inputs, and run to the next recorded event. Steps: 7872; steps with a mismatch: 110.

| Component | Checked | Mismatches |
|---|---|---|
| C1 start or wait | 4986 | **110** |
| C2 which caller | 3944 | 0 |
| C3 which server | 3944 | 0 |
| timing | 7872 (steps) | 0 |
| state bookkeeping | 7872 (steps) | 0 |

C1 counts decisions: a server free at the instant (after the completions at it) while one of the callers it can serve waits at its station, not taken by another server at that instant (callers arriving at the instant included). C2 and C3 count the real starts. Timing and bookkeeping are checked only in steps where every decision matched.

**C1 start or wait at queue (agent 1, agent 2, agent 3): how often the free server started one of the callers it could serve** (4986 decisions, 110 mismatches), by quantities of the deciding server and its station

| deciding server | Decisions | Real starts | Model starts | Mismatches |
|---|---|---|---|---|
| agent 1 | 1849 | 1849 | 1849 | 0 |
| agent 2 | 1599 | 1599 | 1599 | 0 |
| agent 3 | 1538 | 496 | 386 | **110** |

| callers it can serve waiting | Decisions | Real starts | Model starts | Mismatches |
|---|---|---|---|---|
| 1 | 2737 | 2144 | 2034 | **110** |
| 2 | 879 | 545 | 545 | 0 |
| 3 | 507 | 392 | 392 | 0 |
| 4 | 283 | 283 | 283 | 0 |
| 5 | 157 | 157 | 157 | 0 |
| 6 | 106 | 106 | 106 | 0 |
| 7 | 90 | 90 | 90 | 0 |
| 8 | 88 | 88 | 88 | 0 |
| 9 | 65 | 65 | 65 | 0 |
| 10 or more | 74 | 74 | 74 | 0 |

| their longest wait (min) | Decisions | Real starts | Model starts | Mismatches |
|---|---|---|---|---|
| 0–1 | 2693 | 1970 | 1860 | **110** |
| 1–2 | 687 | 480 | 480 | 0 |
| 2–3 | 471 | 391 | 391 | 0 |
| 3–4 | 321 | 300 | 300 | 0 |
| 4–5 | 211 | 203 | 203 | 0 |
| 5–6 | 139 | 137 | 137 | 0 |
| 6–7 | 107 | 107 | 107 | 0 |
| 7–8 | 100 | 99 | 99 | 0 |
| 8–9 | 65 | 65 | 65 | 0 |
| 9–10 | 59 | 59 | 59 | 0 |
| 10–11 | 45 | 45 | 45 | 0 |
| 11–12 | 22 | 22 | 22 | 0 |
| 12–13 | 31 | 31 | 31 | 0 |
| 13–14 | 19 | 19 | 19 | 0 |
| 14–15 | 9 | 9 | 9 | 0 |
| 15–16 | 2 | 2 | 2 | 0 |
| 16–17 | 3 | 3 | 3 | 0 |
| 17–18 | 2 | 2 | 2 | 0 |

| callers waiting in queue | Decisions | Real starts | Model starts | Mismatches |
|---|---|---|---|---|
| 1 | 2518 | 2144 | 2034 | **110** |
| 2 | 1025 | 545 | 545 | 0 |
| 3 | 580 | 392 | 392 | 0 |
| 4 | 283 | 283 | 283 | 0 |
| 5 | 157 | 157 | 157 | 0 |
| 6 | 106 | 106 | 106 | 0 |
| 7 | 90 | 90 | 90 | 0 |
| 8 | 88 | 88 | 88 | 0 |
| 9 | 65 | 65 | 65 | 0 |
| 10 or more | 74 | 74 | 74 | 0 |

| free servers | Decisions | Real starts | Model starts | Mismatches |
|---|---|---|---|---|
| 1 | 2879 | 2129 | 2019 | **110** |
| 2 | 1626 | 1334 | 1334 | 0 |
| 3 | 481 | 481 | 481 | 0 |

| its time since its last completion (min) | Decisions | Real starts | Model starts | Mismatches |
|---|---|---|---|---|
| none today | 508 | 45 | 45 | 0 |
| 0–1 | 2898 | 2898 | 2873 | **25** |
| 1–2 | 278 | 278 | 265 | **13** |
| 2–3 | 179 | 179 | 167 | **12** |
| 3–4 | 138 | 138 | 122 | **16** |
| 4–5 | 95 | 95 | 83 | **12** |
| 5–6 | 71 | 71 | 64 | **7** |
| 6–7 | 58 | 58 | 49 | **9** |
| 7–8 | 53 | 53 | 44 | **9** |
| 8–9 | 31 | 31 | 25 | **6** |
| 9–10 | 13 | 13 | 12 | **1** |
| 10–11 | 21 | 17 | 17 | 0 |
| 11–12 | 14 | 6 | 6 | 0 |
| 12–13 | 14 | 6 | 6 | 0 |
| 13–14 | 19 | 5 | 5 | 0 |
| 14–15 | 20 | 5 | 5 | 0 |
| 15–16 | 8 | 2 | 2 | 0 |
| 16–17 | 13 | 3 | 3 | 0 |
| 17–18 | 15 | 4 | 4 | 0 |
| 18–19 | 17 | 1 | 1 | 0 |
| 19–20 | 14 | 2 | 2 | 0 |
| 20 or more | 509 | 34 | 34 | 0 |

| its completions today | Decisions | Real starts | Model starts | Mismatches |
|---|---|---|---|---|
| 0–4 | 754 | 225 | 214 | **11** |
| 5–9 | 310 | 225 | 205 | **20** |
| 10–14 | 321 | 225 | 204 | **21** |
| 15–19 | 328 | 222 | 204 | **18** |
| 20–24 | 306 | 218 | 199 | **19** |
| 25–29 | 302 | 208 | 199 | **9** |
| 30–34 | 199 | 188 | 182 | **6** |
| 35–39 | 200 | 176 | 170 | **6** |
| 40–44 | 164 | 156 | 156 | 0 |
| 45–49 | 154 | 153 | 153 | 0 |
| 50 or more | 1948 | 1948 | 1948 | 0 |

| length of its work spell that ended with its last completion (min) | Decisions | Real starts | Model starts | Mismatches |
|---|---|---|---|---|
| none today | 508 | 45 | 45 | 0 |
| 0–10 | 2410 | 2160 | 2108 | **52** |
| 10–20 | 791 | 680 | 655 | **25** |
| 20–30 | 495 | 375 | 363 | **12** |
| 30–40 | 235 | 207 | 200 | **7** |
| 40–50 | 141 | 141 | 137 | **4** |
| 50–60 | 109 | 109 | 108 | **1** |
| 60–70 | 131 | 84 | 82 | **2** |
| 70–80 | 88 | 66 | 63 | **3** |
| 80–90 | 44 | 44 | 43 | **1** |
| 90–100 | 28 | 27 | 25 | **2** |
| 100–110 | 6 | 6 | 5 | **1** |

**C1 at queue by two quantities.** Of all pairs of these quantities and of generic quantities of the day so far (time since the last event of each kind; number of events of one kind since the last of another), **deciding server** and **its time since its last completion (min)** together predict the real decisions best (99.2% on days not used to fit the cells; next: deciding server and time since the last completion by agent 3 (min) 99.2%; deciding server and time since the last start by agent 3 (min) 98.6%). Each cell: real starts / decisions, and model starts if different.

| its time since its last completion (min) \ deciding server | agent 1 | agent 2 | agent 3 |
|---|---|---|---|
| none today | 15/15 | 15/15 | 15/478 |
| 0–1 | 1367/1367 | 1162/1162 | 369/369 (model **344**) |
| 1–2 | 176/176 | 89/89 | 13/13 (model **0**) |
| 2–3 | 91/91 | 76/76 | 12/12 (model **0**) |
| 3–4 | 71/71 | 51/51 | 16/16 (model **0**) |
| 4–5 | 47/47 | 36/36 | 12/12 (model **0**) |
| 5–6 | 33/33 | 31/31 | 7/7 (model **0**) |
| 6–7 | 15/15 | 34/34 | 9/9 (model **0**) |
| 7–8 | 17/17 | 27/27 | 9/9 (model **0**) |
| 8–9 | 10/10 | 15/15 | 6/6 (model **0**) |
| 9–10 | 1/1 | 11/11 | 1/1 (model **0**) |
| 10–11 | 3/3 | 14/14 | 0/4 |
| 11–12 |  | 6/6 | 0/8 |
| 12–13 | 1/1 | 5/5 | 0/8 |
| 13–14 |  | 5/5 | 0/14 |
| 14–15 |  | 3/3 | 2/17 |
| 15–16 |  | 2/2 | 0/6 |
| 16–17 | 1/1 | 2/2 | 0/10 |
| 17–18 |  | 3/3 | 1/12 |
| 18–19 |  | 1/1 | 0/16 |
| 19–20 |  | 2/2 | 0/12 |
| 20 or more | 1/1 | 9/9 | 24/499 |

**Example mismatches** (time in minutes from the period start; caller ids as in events.csv)

| Component | Day | Period | Time | What differed |
|---|---|---|---|---|
| C1 start or wait | 1 | 4 | 3.933 | real: agent 3 starts caller 57; model: no caller starts |
| C1 start or wait | 1 | 4 | 8.410 | real: agent 3 starts caller 62; model: no caller starts |
| C1 start or wait | 1 | 5 | 27.266 | real: agent 3 starts caller 91; model: no caller starts |
| C1 start or wait | 1 | 6 | 8.716 | real: agent 3 starts caller 96; model: no caller starts |
| C1 start or wait | 1 | 6 | 15.826 | real: agent 3 starts caller 101; model: no caller starts |
| C1 start or wait | 1 | 6 | 24.599 | real: agent 3 starts caller 106; model: no caller starts |

### Part 2. Input models: subtrace-conditional

Test: univariate W1. Data: days 1–15, 240 periods. Runs per period and configuration: 50. p-values: calibrated null from 20 refits of fit.py; Holm-adjusted across the tested configurations for each output.

W measures how far the PIT values are from uniform. Compare it with "95% if correct", the value W stays below 95% of the time when the model is right.

| Configuration | Output | W | 95% if correct | p-value (Holm) | Mean PIT |
|---|---|---|---|---|---|
| all simulated | y1 | 0.088 | 0.043 | **0.003** | 0.41 |
| all simulated | y2 | 0.078 | 0.043 | **0.003** | 0.42 |
| all simulated | y3 | 0.070 | 0.045 | **0.004** | 0.43 |
| all simulated | y4 | 0.072 | 0.048 | **0.004** | 0.43 |
| arrivals sim, service hist | y1 | 0.048 | 0.049 | 0.053 | 0.45 |
| arrivals sim, service hist | y2 | 0.094 | 0.042 | **0.003** | 0.59 |
| arrivals sim, service hist | y3 | 0.034 | 0.044 | 0.160 | 0.47 |
| arrivals sim, service hist | y4 | 0.036 | 0.055 | 0.215 | 0.46 |
| arrivals hist, service sim | y1 | 0.128 | 0.043 | **0.003** | 0.37 |
| arrivals hist, service sim | y2 | 0.107 | 0.041 | **0.003** | 0.39 |
| arrivals hist, service sim | y3 | 0.100 | 0.043 | **0.003** | 0.40 |
| arrivals hist, service sim | y4 | 0.114 | 0.043 | **0.003** | 0.39 |

Mean PIT: about 0.5 if the model is right; above 0.5, the model underpredicts that output; below 0.5, it overpredicts.

**Importance scores** (shares, sum to 1; read with the W values):

| Output | Arrivals | Service | Logic |
|---|---|---|---|
| y1 | 0.09 | 0.78 | 0.13 |
| y2 | 0.04 | 0.03 | 0.93 |
| y3 | 0.07 | 0.83 | 0.10 |
| y4 | 0.14 | 0.77 | 0.09 |

### Part 3. Input streams, checked directly

Each recorded input stream is compared with what the model itself generates for it: the model was run 20 times from every recorded state with all inputs simulated. Arrivals: the number per period of the day (Poisson test), the gaps between consecutive arrivals within a period; service: the requirements of the callers each server starts, all together and by group (two-sample Kolmogorov-Smirnov). p-values are Holm-adjusted across all streams. The logic does not enter this part, so it can be read even when Part 1 shows mismatches.

**Arrivals per period:** 16 periods, 0 rejected.

| Stream | Recorded | Model | Mean (recorded / model) | 10th percentile | Median | 90th percentile | KS D | p-value (Holm) |
|---|---|---|---|---|---|---|---|---|
| arrivals: gap between consecutive arrivals in a period (min) | 3705 | 74111 | 1.696 / 1.688 | 0.173 / 0.166 | 1.136 / 1.114 | 3.859 / 3.918 | 0.0124 | 1.000 |
| service, agent 1 | 1849 | 34863 | 2.963 / 3.297 | 1.444 / 1.469 | 2.618 / 2.874 | 4.872 / 5.614 | 0.0766 | **0.000** |
| service, agent 2 | 1599 | 31157 | 2.972 / 3.291 | 1.462 / 1.451 | 2.627 / 2.868 | 4.748 / 5.635 | 0.0742 | **0.000** |
| service, agent 3 | 496 | 12564 | 5.821 / 3.306 | 2.868 / 1.455 | 5.188 / 2.889 | 9.376 / 5.669 | 0.4554 | **0.000** |

