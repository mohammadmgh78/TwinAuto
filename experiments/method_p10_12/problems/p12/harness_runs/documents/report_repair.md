## Validation results (harness_documents)

Data: days 1–15.

### Part 1. Logic: step replay

Every instant with a real event was replayed: the simulator was started in the recorded state just before it, with the recorded inputs, and run to the next recorded event. Steps: 5464; steps with a mismatch: 2547.

| Component | Checked | Mismatches |
|---|---|---|
| C1 start or wait | 6772 | **2547** |
| C2 which order | 3143 | 0 |
| C3 which server | 3143 | 0 |
| timing | 5464 (steps) | 0 |
| state bookkeeping | 5464 (steps) | 0 |

C1 counts decisions: a server free at the instant (after the completions at it) while one of the orders it can serve waits at its station, not taken by another server at that instant (orders arriving at the instant included). C2 and C3 count the real starts. Timing and bookkeeping are checked only in steps where every decision matched.

**C1 start or wait at queue (picker 1, picker 2): how often the free server started one of the orders it could serve** (5208 decisions, 3059 mismatches), by quantities of the deciding server and its station

| deciding server | Decisions | Real starts | Model starts | Mismatches |
|---|---|---|---|---|
| picker 1 | 2438 | 921 | 2400 | **1479** |
| picker 2 | 2770 | 658 | 2238 | **1580** |

| orders it can serve waiting | Decisions | Real starts | Model starts | Mismatches |
|---|---|---|---|---|
| 1 | 2134 | 376 | 1629 | **1253** |
| 2 | 2331 | 510 | 2316 | **1806** |
| 3 | 493 | 485 | 485 | 0 |
| 4 | 106 | 99 | 99 | 0 |
| 5 | 60 | 54 | 54 | 0 |
| 6 | 34 | 27 | 27 | 0 |
| 7 | 19 | 13 | 13 | 0 |
| 8 | 8 | 4 | 4 | 0 |
| 9 | 7 | 3 | 3 | 0 |
| 10 or more | 16 | 8 | 8 | 0 |

| their longest wait (min) | Decisions | Real starts | Model starts | Mismatches |
|---|---|---|---|---|
| 0–1 | 874 | 14 | 653 | **639** |
| 1–2 | 432 | 46 | 391 | **345** |
| 2–3 | 554 | 70 | 496 | **426** |
| 3–4 | 688 | 94 | 626 | **532** |
| 4–5 | 728 | 122 | 668 | **546** |
| 5–6 | 764 | 120 | 691 | **571** |
| 6–7 | 841 | 839 | 839 | 0 |
| 7–8 | 78 | 71 | 71 | 0 |
| 8–9 | 58 | 53 | 53 | 0 |
| 9–10 | 30 | 28 | 28 | 0 |
| 10–11 | 38 | 36 | 36 | 0 |
| 11–12 | 29 | 28 | 28 | 0 |
| 12–13 | 13 | 9 | 9 | 0 |
| 13–14 | 18 | 11 | 11 | 0 |
| 14–15 | 18 | 10 | 10 | 0 |
| 15–16 | 11 | 8 | 8 | 0 |
| 16–17 | 1 | 1 | 1 | 0 |
| 17–18 | 9 | 4 | 4 | 0 |
| 18–19 | 4 | 3 | 3 | 0 |
| 19–20 | 1 | 0 | 0 | 0 |
| 20 or more | 19 | 12 | 12 | 0 |

| orders waiting in queue | Decisions | Real starts | Model starts | Mismatches |
|---|---|---|---|---|
| 1 | 1912 | 376 | 1407 | **1031** |
| 2 | 2402 | 510 | 2387 | **1877** |
| 3 | 644 | 485 | 636 | **151** |
| 4 | 106 | 99 | 99 | 0 |
| 5 | 58 | 52 | 52 | 0 |
| 6 | 36 | 29 | 29 | 0 |
| 7 | 19 | 13 | 13 | 0 |
| 8 | 8 | 4 | 4 | 0 |
| 9 | 5 | 1 | 1 | 0 |
| 10 or more | 18 | 10 | 10 | 0 |

| orders waiting in pack_queue | Decisions | Real starts | Model starts | Mismatches |
|---|---|---|---|---|
| 0 | 2511 | 875 | 2297 | **1422** |
| 1 | 2024 | 487 | 1802 | **1315** |
| 2 | 404 | 122 | 360 | **238** |
| 3 | 157 | 65 | 143 | **78** |
| 4 | 98 | 30 | 36 | **6** |
| 5 | 14 | 0 | 0 | 0 |

| free servers | Decisions | Real starts | Model starts | Mismatches |
|---|---|---|---|---|
| 1 | 1033 | 600 | 992 | **392** |
| 2 | 2422 | 739 | 2242 | **1503** |
| 3 | 1753 | 240 | 1404 | **1164** |

| its time since its last completion (min) | Decisions | Real starts | Model starts | Mismatches |
|---|---|---|---|---|
| none today | 139 | 30 | 112 | **82** |
| 0–1 | 1877 | 655 | 1720 | **1065** |
| 1–2 | 577 | 173 | 530 | **357** |
| 2–3 | 531 | 140 | 481 | **341** |
| 3–4 | 366 | 114 | 333 | **219** |
| 4–5 | 250 | 72 | 216 | **144** |
| 5–6 | 183 | 53 | 168 | **115** |
| 6–7 | 173 | 53 | 154 | **101** |
| 7–8 | 129 | 39 | 113 | **74** |
| 8–9 | 113 | 30 | 97 | **67** |
| 9–10 | 99 | 23 | 79 | **56** |
| 10–11 | 86 | 30 | 70 | **40** |
| 11–12 | 77 | 25 | 67 | **42** |
| 12–13 | 52 | 16 | 45 | **29** |
| 13–14 | 44 | 13 | 41 | **28** |
| 14–15 | 50 | 12 | 44 | **32** |
| 15–16 | 47 | 13 | 38 | **25** |
| 16–17 | 53 | 10 | 45 | **35** |
| 17–18 | 39 | 11 | 34 | **23** |
| 18–19 | 19 | 7 | 16 | **9** |
| 19–20 | 20 | 2 | 14 | **12** |
| 20 or more | 284 | 58 | 221 | **163** |

| its completions today | Decisions | Real starts | Model starts | Mismatches |
|---|---|---|---|---|
| 0–4 | 602 | 150 | 513 | **363** |
| 5–9 | 486 | 150 | 437 | **287** |
| 10–14 | 491 | 150 | 452 | **302** |
| 15–19 | 446 | 150 | 373 | **223** |
| 20–24 | 511 | 150 | 412 | **262** |
| 25–29 | 597 | 150 | 531 | **381** |
| 30–34 | 500 | 148 | 466 | **318** |
| 35–39 | 448 | 138 | 399 | **261** |
| 40–44 | 374 | 116 | 331 | **215** |
| 45–49 | 252 | 97 | 239 | **142** |
| 50 or more | 501 | 180 | 485 | **305** |

| length of its work spell that ended with its last completion (min) | Decisions | Real starts | Model starts | Mismatches |
|---|---|---|---|---|
| none today | 139 | 30 | 112 | **82** |
| 0–10 | 4115 | 1160 | 3690 | **2530** |
| 10–20 | 588 | 235 | 519 | **284** |
| 20–30 | 235 | 101 | 210 | **109** |
| 30–40 | 79 | 37 | 63 | **26** |
| 40–50 | 34 | 12 | 31 | **19** |
| 50–60 | 18 | 4 | 13 | **9** |

**C1 at queue by two quantities.** Of all pairs of these quantities and of generic quantities of the day so far (time since the last event of each kind; number of events of one kind since the last of another), **orders it can serve waiting** and **their longest wait (min)** together predict the real decisions best (98.2% on days not used to fit the cells; next: their longest wait (min) and orders waiting in queue 96.0%; their longest wait (min) and arrivals since the last completion by picker 1 90.8%). Each cell: real starts / decisions, and model starts if different.

| their longest wait (min) \ orders it can serve waiting | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 or more |
|---|---|---|---|---|---|---|---|---|---|---|
| 0–1 | 0/657 (model **436**) | 0/203 (model **203**) | 14/14 |  |  |  |  |  |  |  |
| 1–2 | 0/176 (model **138**) | 0/208 (model **207**) | 45/46 | 1/2 |  |  |  |  |  |  |
| 2–3 | 0/212 (model **154**) | 0/272 (model **272**) | 67/67 | 3/3 |  |  |  |  |  |  |
| 3–4 | 0/230 (model **173**) | 0/360 (model **359**) | 82/83 | 10/12 | 2/3 |  |  |  |  |  |
| 4–5 | 0/219 (model **162**) | 0/386 (model **384**) | 104/105 | 14/14 | 3/3 | 1/1 |  |  |  |  |
| 5–6 | 0/260 (model **190**) | 0/384 (model **381**) | 101/101 | 11/11 | 5/5 | 3/3 |  |  |  |  |
| 6–7 | 348/350 | 448/448 | 19/19 | 13/13 | 7/7 | 3/3 | 1/1 |  |  |  |
| 7–8 | 13/15 | 19/19 | 14/16 | 13/14 | 6/8 | 4/4 |  | 2/2 |  |  |
| 8–9 | 10/10 | 17/19 | 12/12 | 6/6 | 5/6 | 2/4 | 1/1 |  |  |  |
| 9–10 | 1/1 | 8/9 | 5/5 | 7/7 | 2/2 | 3/4 | 1/1 | 1/1 |  |  |
| 10–11 | 2/2 | 6/6 | 9/10 | 5/5 | 4/4 | 6/6 | 4/5 |  |  |  |
| 11–12 |  | 6/7 | 5/5 | 7/7 | 8/8 | 1/1 | 1/1 |  |  |  |
| 12–13 |  | 2/6 | 1/1 | 2/2 | 3/3 | 1/1 |  |  |  |  |
| 13–14 | 2/2 | 2/2 | 1/3 | 2/4 | 3/5 |  | 0/1 |  | 1/1 |  |
| 14–15 |  | 1/1 | 2/2 | 4/4 | 1/1 |  | 2/4 | 0/4 | 0/2 |  |
| 15–16 |  | 1/1 | 4/4 | 1/2 | 2/2 | 0/2 |  |  |  |  |
| 16–17 |  |  |  |  | 1/1 |  |  |  |  |  |
| 17–18 |  |  |  |  | 1/1 |  |  |  | 1/2 | 2/6 |
| 18–19 |  |  |  |  |  |  |  |  |  | 3/4 |
| 19–20 |  |  |  |  |  |  |  |  | 0/1 |  |
| 20 or more |  |  |  |  | 1/1 | 3/5 | 3/5 | 1/1 | 1/1 | 3/6 |

**Example mismatches** (time in minutes from the period start; order ids as in events.csv)

| Component | Day | Period | Time | What differed |
|---|---|---|---|---|
| C1 start or wait | 1 | 0 | 3.060 | real: no order starts; model: picker 1 starts order 1 |
| C1 start or wait | 1 | 0 | 6.270 | real: no order starts; model: picker 1 starts order 1, picker 2 starts order 2 |
| C1 start or wait | 1 | 0 | 9.060 | real: picker 1 starts order 1; model: picker 1 starts order 1, picker 2 starts order 2 |
| C1 start or wait | 1 | 0 | 12.006 | real: no order starts; model: picker 2 starts order 2 |
| C1 start or wait | 1 | 0 | 15.022 | real: the packer starts order 1; model: picker 1 starts order 3, the packer starts order 1 |
| C1 start or wait | 1 | 0 | 15.796 | real: no order starts; model: picker 1 starts order 3, picker 2 starts order 4 |

### Part 2. Input models: subtrace-conditional

Test: univariate W1. Data: days 1–15, 240 periods. Runs per period and configuration: 50. p-values: calibrated null from 20 refits of fit.py; Holm-adjusted across the tested configurations for each output.

W measures how far the PIT values are from uniform. Compare it with "95% if correct", the value W stays below 95% of the time when the model is right.

| Configuration | Output | W | 95% if correct | p-value (Holm) | Mean PIT |
|---|---|---|---|---|---|
| all simulated | y1 | 0.437 | 0.039 | **0.003** | 0.94 |
| all simulated | y2 | 0.340 | 0.046 | **0.003** | 0.84 |
| all simulated | y3 | 0.014 | 0.039 | 1.000 | 0.50 |
| all simulated | y4 | 0.392 | 0.045 | **0.003** | 0.89 |
| arrivals sim, service hist | y1 | 0.448 | 0.038 | **0.003** | 0.95 |
| arrivals sim, service hist | y2 | 0.379 | 0.037 | **0.003** | 0.88 |
| arrivals sim, service hist | y3 | 0.017 | 0.038 | 1.000 | 0.50 |
| arrivals sim, service hist | y4 | 0.398 | 0.041 | **0.003** | 0.90 |
| arrivals hist, service sim | y1 | 0.446 | 0.040 | **0.003** | 0.95 |
| arrivals hist, service sim | y2 | 0.355 | 0.044 | **0.003** | 0.85 |
| arrivals hist, service sim | y3 | 0.029 | 0.040 | 0.497 | 0.53 |
| arrivals hist, service sim | y4 | 0.441 | 0.040 | **0.003** | 0.94 |

Mean PIT: about 0.5 if the model is right; above 0.5, the model underpredicts that output; below 0.5, it overpredicts.

**Importance scores** (shares, sum to 1; read with the W values):

| Output | Arrivals | Service | Logic |
|---|---|---|---|
| y1 | 0.00 | 0.00 | 1.00 |
| y2 | 0.00 | 0.01 | 0.99 |
| y3 | 0.02 | 0.01 | 0.96 |
| y4 | 0.01 | 0.00 | 0.99 |

### Part 3. Input streams, checked directly

Each recorded input stream is compared with what the model itself generates for it: the model was run 20 times from every recorded state with all inputs simulated. Arrivals: the number per period of the day (Poisson test), the gaps between consecutive arrivals within a period and the size of the orders; service: the requirements of the orders each server starts, all together and by group (two-sample Kolmogorov-Smirnov). p-values are Holm-adjusted across all streams. The logic does not enter this part, so it can be read even when Part 1 shows mismatches.

**Arrivals per period:** 16 periods, 0 rejected.

| Stream | Recorded | Model | Mean (recorded / model) | 10th percentile | Median | 90th percentile | KS D | p-value (Holm) |
|---|---|---|---|---|---|---|---|---|
| arrivals: gap between consecutive arrivals in a period (min) | 1354 | 27056 | 3.621 / 3.644 | 0.413 / 0.378 | 2.57 / 2.56 | 8.446 / 8.474 | 0.0175 | 1.000 |
| arrivals: size | 1594 | 31841 | 3.991 / 4.008 | 2.0 / 2.0 | 4.0 / 4.0 | 6.0 / 6.0 | 0.0139 | 1.000 |
| service, picker 1 | 921 | 20222 | 4.555 / 4.604 | 2.245 / 2.311 | 4.157 / 4.154 | 7.424 / 7.448 | 0.0213 | 1.000 |
| service, picker 1, size 1-2 | 198 | 3956 | 2.504 / 4.604 | 1.464 / 2.298 | 2.393 / 4.143 | 3.635 / 7.497 | 0.5568 | **0.000** |
| service, picker 1, size 3-5 | 557 | 12611 | 4.566 / 4.613 | 2.853 / 2.322 | 4.295 / 4.158 | 6.546 / 7.453 | 0.1241 | **0.000** |
| service, picker 1, size 6+ | 166 | 3655 | 6.966 / 4.575 | 4.208 / 2.291 | 6.457 / 4.147 | 10.154 / 7.404 | 0.4723 | **0.000** |
| service, picker 2 | 658 | 16207 | 4.603 / 4.588 | 2.359 / 2.303 | 4.289 / 4.127 | 7.342 / 7.436 | 0.0437 | 1.000 |
| service, picker 2, size 1-2 | 123 | 3253 | 2.586 / 4.615 | 1.488 / 2.302 | 2.585 / 4.139 | 3.535 / 7.531 | 0.5428 | **0.000** |
| service, picker 2, size 3-5 | 413 | 10077 | 4.496 / 4.575 | 2.857 / 2.3 | 4.291 / 4.115 | 6.485 / 7.409 | 0.1201 | **0.000** |
| service, picker 2, size 6+ | 122 | 2877 | 7.0 / 4.601 | 4.67 / 2.31 | 6.745 / 4.15 | 9.714 / 7.373 | 0.5201 | **0.000** |
| service, the packer | 1564 | 35679 | 2.51 / 2.51 | 1.448 / 1.444 | 2.321 / 2.342 | 3.774 / 3.79 | 0.0145 | 1.000 |

