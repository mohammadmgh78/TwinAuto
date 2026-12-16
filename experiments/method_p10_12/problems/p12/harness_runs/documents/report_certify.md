## Validation results (harness_documents_heldout)

Data: days 16–30 (held out).

### Part 1. Logic: step replay

Every instant with a real event was replayed: the simulator was started in the recorded state just before it, with the recorded inputs, and run to the next recorded event. Steps: 5212; steps with a mismatch: 2554.

| Component | Checked | Mismatches |
|---|---|---|
| C1 start or wait | 6532 | **2554** |
| C2 which order | 2955 | 0 |
| C3 which server | 2955 | 0 |
| timing | 5212 (steps) | 0 |
| state bookkeeping | 5212 (steps) | 0 |

C1 counts decisions: a server free at the instant (after the completions at it) while one of the orders it can serve waits at its station, not taken by another server at that instant (orders arriving at the instant included). C2 and C3 count the real starts. Timing and bookkeeping are checked only in steps where every decision matched.

**C1 start or wait at queue (picker 1, picker 2): how often the free server started one of the orders it could serve** (5061 decisions, 3051 mismatches), by quantities of the deciding server and its station

| deciding server | Decisions | Real starts | Model starts | Mismatches |
|---|---|---|---|---|
| picker 1 | 2361 | 893 | 2357 | **1464** |
| picker 2 | 2700 | 591 | 2178 | **1587** |

| orders it can serve waiting | Decisions | Real starts | Model starts | Mismatches |
|---|---|---|---|---|
| 1 | 2210 | 384 | 1691 | **1307** |
| 2 | 2255 | 505 | 2249 | **1744** |
| 3 | 490 | 489 | 489 | 0 |
| 4 | 55 | 55 | 55 | 0 |
| 5 | 17 | 17 | 17 | 0 |
| 6 | 20 | 20 | 20 | 0 |
| 7 | 11 | 11 | 11 | 0 |
| 8 | 3 | 3 | 3 | 0 |

| their longest wait (min) | Decisions | Real starts | Model starts | Mismatches |
|---|---|---|---|---|
| 0–1 | 853 | 15 | 620 | **605** |
| 1–2 | 463 | 26 | 403 | **377** |
| 2–3 | 567 | 83 | 510 | **427** |
| 3–4 | 650 | 112 | 595 | **483** |
| 4–5 | 717 | 109 | 659 | **550** |
| 5–6 | 788 | 117 | 726 | **609** |
| 6–7 | 865 | 864 | 864 | 0 |
| 7–8 | 50 | 50 | 50 | 0 |
| 8–9 | 35 | 35 | 35 | 0 |
| 9–10 | 15 | 15 | 15 | 0 |
| 10–11 | 17 | 17 | 17 | 0 |
| 11–12 | 10 | 10 | 10 | 0 |
| 12–13 | 9 | 9 | 9 | 0 |
| 13–14 | 5 | 5 | 5 | 0 |
| 14–15 | 2 | 2 | 2 | 0 |
| 15–16 | 1 | 1 | 1 | 0 |
| 16–17 | 4 | 4 | 4 | 0 |
| 17–18 | 5 | 5 | 5 | 0 |
| 18–19 | 3 | 3 | 3 | 0 |
| 19–20 | 1 | 1 | 1 | 0 |
| 20 or more | 1 | 1 | 1 | 0 |

| orders waiting in queue | Decisions | Real starts | Model starts | Mismatches |
|---|---|---|---|---|
| 1 | 1946 | 384 | 1427 | **1043** |
| 2 | 2393 | 505 | 2387 | **1882** |
| 3 | 616 | 489 | 615 | **126** |
| 4 | 55 | 55 | 55 | 0 |
| 5 | 17 | 17 | 17 | 0 |
| 6 | 20 | 20 | 20 | 0 |
| 7 | 11 | 11 | 11 | 0 |
| 8 | 3 | 3 | 3 | 0 |

| orders waiting in pack_queue | Decisions | Real starts | Model starts | Mismatches |
|---|---|---|---|---|
| 0 | 2692 | 900 | 2448 | **1548** |
| 1 | 1985 | 497 | 1759 | **1262** |
| 2 | 288 | 67 | 251 | **184** |
| 3 | 79 | 18 | 70 | **52** |
| 4 | 17 | 2 | 7 | **5** |

| free servers | Decisions | Real starts | Model starts | Mismatches |
|---|---|---|---|---|
| 1 | 907 | 515 | 903 | **388** |
| 2 | 2354 | 725 | 2200 | **1475** |
| 3 | 1800 | 244 | 1432 | **1188** |

| its time since its last completion (min) | Decisions | Real starts | Model starts | Mismatches |
|---|---|---|---|---|
| none today | 138 | 30 | 110 | **80** |
| 0–1 | 1711 | 573 | 1611 | **1038** |
| 1–2 | 579 | 150 | 533 | **383** |
| 2–3 | 476 | 138 | 440 | **302** |
| 3–4 | 334 | 102 | 303 | **201** |
| 4–5 | 270 | 90 | 240 | **150** |
| 5–6 | 183 | 53 | 160 | **107** |
| 6–7 | 142 | 38 | 116 | **78** |
| 7–8 | 120 | 39 | 107 | **68** |
| 8–9 | 107 | 33 | 91 | **58** |
| 9–10 | 95 | 22 | 71 | **49** |
| 10–11 | 67 | 15 | 52 | **37** |
| 11–12 | 83 | 21 | 72 | **51** |
| 12–13 | 82 | 19 | 72 | **53** |
| 13–14 | 69 | 24 | 57 | **33** |
| 14–15 | 56 | 15 | 46 | **31** |
| 15–16 | 60 | 11 | 54 | **43** |
| 16–17 | 45 | 11 | 35 | **24** |
| 17–18 | 57 | 19 | 54 | **35** |
| 18–19 | 33 | 10 | 30 | **20** |
| 19–20 | 32 | 7 | 26 | **19** |
| 20 or more | 322 | 64 | 255 | **191** |

| its completions today | Decisions | Real starts | Model starts | Mismatches |
|---|---|---|---|---|
| 0–4 | 619 | 150 | 510 | **360** |
| 5–9 | 500 | 150 | 450 | **300** |
| 10–14 | 490 | 150 | 442 | **292** |
| 15–19 | 533 | 150 | 468 | **318** |
| 20–24 | 619 | 150 | 548 | **398** |
| 25–29 | 492 | 150 | 451 | **301** |
| 30–34 | 517 | 143 | 459 | **316** |
| 35–39 | 374 | 119 | 337 | **218** |
| 40–44 | 296 | 97 | 268 | **171** |
| 45–49 | 226 | 81 | 210 | **129** |
| 50 or more | 395 | 144 | 392 | **248** |

| length of its work spell that ended with its last completion (min) | Decisions | Real starts | Model starts | Mismatches |
|---|---|---|---|---|
| none today | 138 | 30 | 110 | **80** |
| 0–10 | 4190 | 1151 | 3751 | **2600** |
| 10–20 | 515 | 189 | 470 | **281** |
| 20–30 | 107 | 48 | 101 | **53** |
| 30–40 | 25 | 19 | 25 | **6** |
| 40–50 | 23 | 17 | 20 | **3** |
| 50–60 | 20 | 13 | 20 | **7** |
| 60–70 | 8 | 7 | 8 | **1** |
| 70–80 | 3 | 3 | 3 | 0 |
| 80–90 | 4 | 4 | 4 | 0 |
| 90–100 | 7 | 2 | 7 | **5** |
| 100–110 | 21 | 1 | 16 | **15** |

**C1 at queue by two quantities.** Of all pairs of these quantities and of generic quantities of the day so far (time since the last event of each kind; number of events of one kind since the last of another), **orders it can serve waiting** and **their longest wait (min)** together predict the real decisions best (99.0% on days not used to fit the cells; next: their longest wait (min) and orders waiting in queue 96.9%; their longest wait (min) and arrivals since the last completion by picker 1 91.7%). Each cell: real starts / decisions, and model starts if different.

| their longest wait (min) \ orders it can serve waiting | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| 0–1 | 0/694 (model **461**) | 0/144 (model **144**) | 15/15 |  |  |  |  |  |
| 1–2 | 0/235 (model **175**) | 0/202 (model **202**) | 26/26 |  |  |  |  |  |
| 2–3 | 0/217 (model **160**) | 0/267 (model **267**) | 81/81 | 1/1 | 1/1 |  |  |  |
| 3–4 | 0/215 (model **162**) | 0/323 (model **321**) | 100/100 | 12/12 |  |  |  |  |
| 4–5 | 0/222 (model **168**) | 0/385 (model **382**) | 104/105 | 5/5 |  |  |  |  |
| 5–6 | 0/243 (model **181**) | 0/428 (model **428**) | 108/108 | 3/3 | 4/4 | 2/2 |  |  |
| 6–7 | 363/363 | 463/464 | 20/20 | 13/13 | 2/2 | 3/3 |  |  |
| 7–8 | 9/9 | 22/22 | 11/11 | 6/6 | 2/2 |  |  |  |
| 8–9 | 9/9 | 11/11 | 11/11 | 2/2 | 1/1 | 1/1 |  |  |
| 9–10 | 2/2 | 4/4 | 4/4 | 3/3 | 1/1 |  | 1/1 |  |
| 10–11 | 1/1 | 4/4 | 2/2 | 6/6 | 1/1 | 3/3 |  |  |
| 11–12 |  | 1/1 | 3/3 | 2/2 |  | 2/2 | 2/2 |  |
| 12–13 |  |  | 1/1 | 1/1 | 3/3 | 2/2 | 2/2 |  |
| 13–14 |  |  | 1/1 | 1/1 |  | 1/1 | 1/1 | 1/1 |
| 14–15 |  |  |  |  |  | 1/1 | 1/1 |  |
| 15–16 |  |  |  |  | 1/1 |  |  |  |
| 16–17 |  |  |  |  | 1/1 | 2/2 |  | 1/1 |
| 17–18 |  |  | 1/1 |  |  | 3/3 | 1/1 |  |
| 18–19 |  |  | 1/1 |  |  |  | 1/1 | 1/1 |
| 19–20 |  |  |  |  |  |  | 1/1 |  |
| 20 or more |  |  |  |  |  |  | 1/1 |  |

**Example mismatches** (time in minutes from the period start; order ids as in events.csv)

| Component | Day | Period | Time | What differed |
|---|---|---|---|---|
| C1 start or wait | 16 | 0 | 0.405 | real: no order starts; model: picker 1 starts order 1 |
| C1 start or wait | 16 | 0 | 5.223 | real: no order starts; model: picker 1 starts order 1, picker 2 starts order 2 |
| C1 start or wait | 16 | 0 | 6.405 | real: picker 1 starts order 1; model: picker 1 starts order 1, picker 2 starts order 2 |
| C1 start or wait | 16 | 0 | 8.083 | real: the packer starts order 1; model: picker 1 starts order 2, the packer starts order 1 |
| C1 start or wait | 16 | 0 | 8.732 | real: no order starts; model: picker 1 starts order 2, picker 2 starts order 3 |
| C1 start or wait | 16 | 0 | 9.985 | real: no order starts; model: picker 1 starts order 2, picker 2 starts order 3 |

### Part 2. Input models: subtrace-conditional

Test: univariate W1. Data: days 16–30 (held out), 240 periods. Runs per period and configuration: 50. p-values: calibrated null from 20 refits of fit.py; Holm-adjusted across the tested configurations for each output.

W measures how far the PIT values are from uniform. Compare it with "95% if correct", the value W stays below 95% of the time when the model is right.

| Configuration | Output | W | 95% if correct | p-value (Holm) | Mean PIT |
|---|---|---|---|---|---|
| all simulated | y1 | 0.448 | 0.044 | **0.003** | 0.95 |
| all simulated | y2 | 0.347 | 0.050 | **0.003** | 0.85 |
| all simulated | y3 | 0.017 | 0.039 | 0.556 | 0.51 |
| all simulated | y4 | 0.404 | 0.046 | **0.003** | 0.90 |
| arrivals sim, service hist | y1 | 0.453 | 0.036 | **0.003** | 0.95 |
| arrivals sim, service hist | y2 | 0.402 | 0.038 | **0.003** | 0.90 |
| arrivals sim, service hist | y3 | 0.040 | 0.038 | 0.072 | 0.46 |
| arrivals sim, service hist | y4 | 0.408 | 0.040 | **0.003** | 0.91 |
| arrivals hist, service sim | y1 | 0.463 | 0.040 | **0.003** | 0.96 |
| arrivals hist, service sim | y2 | 0.357 | 0.050 | **0.003** | 0.86 |
| arrivals hist, service sim | y3 | 0.048 | 0.036 | **0.024** | 0.55 |
| arrivals hist, service sim | y4 | 0.464 | 0.042 | **0.003** | 0.96 |

Mean PIT: about 0.5 if the model is right; above 0.5, the model underpredicts that output; below 0.5, it overpredicts.

**Importance scores** (shares, sum to 1; read with the W values):

| Output | Arrivals | Service | Logic |
|---|---|---|---|
| y1 | 0.00 | 0.00 | 1.00 |
| y2 | 0.00 | 0.02 | 0.98 |
| y3 | 0.02 | 0.02 | 0.96 |
| y4 | 0.02 | 0.00 | 0.98 |

### Part 3. Input streams, checked directly

Each recorded input stream is compared with what the model itself generates for it: the model was run 20 times from every recorded state with all inputs simulated. Arrivals: the number per period of the day (Poisson test), the gaps between consecutive arrivals within a period and the size of the orders; service: the requirements of the orders each server starts, all together and by group (two-sample Kolmogorov-Smirnov). p-values are Holm-adjusted across all streams. The logic does not enter this part, so it can be read even when Part 1 shows mismatches.

**Arrivals per period:** 16 periods, 0 rejected.

| Stream | Recorded | Model | Mean (recorded / model) | 10th percentile | Median | 90th percentile | KS D | p-value (Holm) |
|---|---|---|---|---|---|---|---|---|
| arrivals: gap between consecutive arrivals in a period (min) | 1254 | 27227 | 3.863 / 3.657 | 0.386 / 0.383 | 2.664 / 2.569 | 8.797 / 8.44 | 0.0343 | 1.000 |
| arrivals: size | 1493 | 32009 | 3.933 / 3.995 | 2.0 / 2.0 | 4.0 / 4.0 | 6.0 / 6.0 | 0.0151 | 1.000 |
| service, picker 1 | 893 | 20226 | 4.478 / 4.581 | 2.246 / 2.32 | 4.102 / 4.144 | 7.464 / 7.371 | 0.0263 | 1.000 |
| service, picker 1, size 1-2 | 185 | 4021 | 2.587 / 4.592 | 1.641 / 2.31 | 2.474 / 4.131 | 3.844 / 7.348 | 0.539 | **0.000** |
| service, picker 1, size 3-5 | 550 | 12545 | 4.446 / 4.573 | 2.677 / 2.321 | 4.135 / 4.135 | 6.696 / 7.354 | 0.0771 | 0.079 |
| service, picker 1, size 6+ | 158 | 3660 | 6.803 / 4.598 | 4.639 / 2.339 | 6.62 / 4.191 | 9.195 / 7.431 | 0.4985 | **0.000** |
| service, picker 2 | 591 | 15541 | 4.663 / 4.613 | 2.335 / 2.322 | 4.266 / 4.153 | 7.261 / 7.454 | 0.0386 | 1.000 |
| service, picker 2, size 1-2 | 120 | 3104 | 2.621 / 4.623 | 1.638 / 2.377 | 2.635 / 4.183 | 3.579 / 7.464 | 0.5496 | **0.000** |
| service, picker 2, size 3-5 | 359 | 9656 | 4.666 / 4.616 | 2.822 / 2.331 | 4.415 / 4.145 | 6.686 / 7.454 | 0.1239 | **0.001** |
| service, picker 2, size 6+ | 112 | 2781 | 6.841 / 4.593 | 4.278 / 2.254 | 6.34 / 4.163 | 10.117 / 7.444 | 0.4578 | **0.000** |
| service, the packer | 1471 | 34450 | 2.494 / 2.516 | 1.425 / 1.445 | 2.362 / 2.339 | 3.805 / 3.802 | 0.023 | 1.000 |

