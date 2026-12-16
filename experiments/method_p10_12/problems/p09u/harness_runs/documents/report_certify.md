## Validation results (harness_documents_heldout)

Data: days 16–30 (held out).

### Part 1. Logic: step replay

Every instant with a real event was replayed: the simulator was started in the recorded state just before it, with the recorded inputs, and run to the next recorded event. Steps: 7704; steps with a mismatch: 149.

| Component | Checked | Mismatches |
|---|---|---|
| C1 start or wait | 4795 | **149** |
| C2 which caller | 3859 | 0 |
| C3 which server | 3859 | 0 |
| timing | 7704 (steps) | 0 |
| state bookkeeping | 7704 (steps) | 0 |

C1 counts decisions: a server free at the instant (after the completions at it) while one of the callers it can serve waits at its station, not taken by another server at that instant (callers arriving at the instant included). C2 and C3 count the real starts. Timing and bookkeeping are checked only in steps where every decision matched.

**C1 start or wait at queue (agent 1, agent 2, agent 3): how often the free server started one of the callers it could serve** (4795 decisions, 149 mismatches), by quantities of the deciding server and its station

| deciding server | Decisions | Real starts | Model starts | Mismatches |
|---|---|---|---|---|
| agent 1 | 1803 | 1803 | 1803 | 0 |
| agent 2 | 1564 | 1564 | 1564 | 0 |
| agent 3 | 1428 | 492 | 343 | **149** |

| callers it can serve waiting | Decisions | Real starts | Model starts | Mismatches |
|---|---|---|---|---|
| 1 | 2771 | 2258 | 2109 | **149** |
| 2 | 807 | 509 | 509 | 0 |
| 3 | 481 | 356 | 356 | 0 |
| 4 | 230 | 230 | 230 | 0 |
| 5 | 150 | 150 | 150 | 0 |
| 6 | 107 | 107 | 107 | 0 |
| 7 | 61 | 61 | 61 | 0 |
| 8 | 34 | 34 | 34 | 0 |
| 9 | 29 | 29 | 29 | 0 |
| 10 or more | 125 | 125 | 125 | 0 |

| their longest wait (min) | Decisions | Real starts | Model starts | Mismatches |
|---|---|---|---|---|
| 0–1 | 2688 | 2058 | 1909 | **149** |
| 1–2 | 667 | 480 | 480 | 0 |
| 2–3 | 434 | 342 | 342 | 0 |
| 3–4 | 309 | 286 | 286 | 0 |
| 4–5 | 177 | 174 | 174 | 0 |
| 5–6 | 133 | 132 | 132 | 0 |
| 6–7 | 96 | 96 | 96 | 0 |
| 7–8 | 61 | 61 | 61 | 0 |
| 8–9 | 32 | 32 | 32 | 0 |
| 9–10 | 32 | 32 | 32 | 0 |
| 10–11 | 26 | 26 | 26 | 0 |
| 11–12 | 15 | 15 | 15 | 0 |
| 12–13 | 28 | 28 | 28 | 0 |
| 13–14 | 22 | 22 | 22 | 0 |
| 14–15 | 8 | 8 | 8 | 0 |
| 15–16 | 3 | 3 | 3 | 0 |
| 16–17 | 4 | 4 | 4 | 0 |
| 17–18 | 6 | 6 | 6 | 0 |
| 18–19 | 2 | 2 | 2 | 0 |
| 19–20 | 5 | 5 | 5 | 0 |
| 20 or more | 47 | 47 | 47 | 0 |

| callers waiting in queue | Decisions | Real starts | Model starts | Mismatches |
|---|---|---|---|---|
| 1 | 2598 | 2258 | 2109 | **149** |
| 2 | 898 | 509 | 509 | 0 |
| 3 | 563 | 356 | 356 | 0 |
| 4 | 230 | 230 | 230 | 0 |
| 5 | 150 | 150 | 150 | 0 |
| 6 | 107 | 107 | 107 | 0 |
| 7 | 61 | 61 | 61 | 0 |
| 8 | 34 | 34 | 34 | 0 |
| 9 | 29 | 29 | 29 | 0 |
| 10 or more | 125 | 125 | 125 | 0 |

| free servers | Decisions | Real starts | Model starts | Mismatches |
|---|---|---|---|---|
| 1 | 2750 | 2069 | 1920 | **149** |
| 2 | 1571 | 1316 | 1316 | 0 |
| 3 | 474 | 474 | 474 | 0 |

| its time since its last completion (min) | Decisions | Real starts | Model starts | Mismatches |
|---|---|---|---|---|
| none today | 367 | 45 | 45 | 0 |
| 0–1 | 2744 | 2744 | 2700 | **44** |
| 1–2 | 334 | 334 | 318 | **16** |
| 2–3 | 190 | 190 | 172 | **18** |
| 3–4 | 146 | 146 | 129 | **17** |
| 4–5 | 101 | 101 | 87 | **14** |
| 5–6 | 75 | 75 | 62 | **13** |
| 6–7 | 56 | 56 | 42 | **14** |
| 7–8 | 29 | 29 | 21 | **8** |
| 8–9 | 21 | 21 | 20 | **1** |
| 9–10 | 21 | 21 | 17 | **4** |
| 10–11 | 17 | 12 | 12 | 0 |
| 11–12 | 16 | 6 | 6 | 0 |
| 12–13 | 20 | 12 | 12 | 0 |
| 13–14 | 17 | 7 | 7 | 0 |
| 14–15 | 19 | 7 | 7 | 0 |
| 15–16 | 14 | 5 | 5 | 0 |
| 16–17 | 16 | 7 | 7 | 0 |
| 17–18 | 16 | 4 | 4 | 0 |
| 18–19 | 11 | 3 | 3 | 0 |
| 19–20 | 10 | 3 | 3 | 0 |
| 20 or more | 555 | 31 | 31 | 0 |

| its completions today | Decisions | Real starts | Model starts | Mismatches |
|---|---|---|---|---|
| 0–4 | 609 | 225 | 207 | **18** |
| 5–9 | 274 | 225 | 202 | **23** |
| 10–14 | 386 | 225 | 208 | **17** |
| 15–19 | 385 | 225 | 202 | **23** |
| 20–24 | 293 | 225 | 193 | **32** |
| 25–29 | 270 | 213 | 188 | **25** |
| 30–34 | 213 | 182 | 175 | **7** |
| 35–39 | 184 | 168 | 165 | **3** |
| 40–44 | 164 | 154 | 153 | **1** |
| 45–49 | 150 | 150 | 150 | 0 |
| 50 or more | 1867 | 1867 | 1867 | 0 |

| length of its work spell that ended with its last completion (min) | Decisions | Real starts | Model starts | Mismatches |
|---|---|---|---|---|
| none today | 367 | 45 | 45 | 0 |
| 0–10 | 2721 | 2303 | 2211 | **92** |
| 10–20 | 752 | 648 | 624 | **24** |
| 20–30 | 322 | 322 | 309 | **13** |
| 30–40 | 211 | 200 | 195 | **5** |
| 40–50 | 147 | 133 | 124 | **9** |
| 50–60 | 63 | 63 | 60 | **3** |
| 60–70 | 29 | 29 | 27 | **2** |
| 70–80 | 27 | 27 | 27 | 0 |
| 80–90 | 20 | 20 | 19 | **1** |
| 90–100 | 81 | 21 | 21 | 0 |
| 100–110 | 16 | 9 | 9 | 0 |
| 110–120 | 6 | 6 | 6 | 0 |
| 120–130 | 8 | 8 | 8 | 0 |
| 130–140 | 7 | 7 | 7 | 0 |
| 140–150 | 8 | 8 | 8 | 0 |
| 150 or more | 10 | 10 | 10 | 0 |

**C1 at queue by two quantities.** Of all pairs of these quantities and of generic quantities of the day so far (time since the last event of each kind; number of events of one kind since the last of another), **deciding server** and **its time since its last completion (min)** together predict the real decisions best (99.1% on days not used to fit the cells; next: deciding server and time since the last completion by agent 3 (min) 99.1%; deciding server and time since the last start by agent 3 (min) 98.6%). Each cell: real starts / decisions, and model starts if different.

| its time since its last completion (min) \ deciding server | agent 1 | agent 2 | agent 3 |
|---|---|---|---|
| none today | 15/15 | 15/15 | 15/337 |
| 0–1 | 1295/1295 | 1105/1105 | 344/344 (model **300**) |
| 1–2 | 196/196 | 122/122 | 16/16 (model **0**) |
| 2–3 | 110/110 | 62/62 | 18/18 (model **0**) |
| 3–4 | 66/66 | 63/63 | 17/17 (model **0**) |
| 4–5 | 45/45 | 42/42 | 14/14 (model **0**) |
| 5–6 | 34/34 | 28/28 | 13/13 (model **0**) |
| 6–7 | 9/9 | 33/33 | 14/14 (model **0**) |
| 7–8 | 11/11 | 10/10 | 8/8 (model **0**) |
| 8–9 | 9/9 | 11/11 | 1/1 (model **0**) |
| 9–10 | 4/4 | 13/13 | 4/4 (model **0**) |
| 10–11 | 1/1 | 11/11 | 0/5 |
| 11–12 | 3/3 | 3/3 | 0/10 |
| 12–13 | 3/3 | 9/9 | 0/8 |
| 13–14 |  | 6/6 | 1/11 |
| 14–15 |  | 7/7 | 0/12 |
| 15–16 |  | 4/4 | 1/10 |
| 16–17 | 1/1 | 5/5 | 1/10 |
| 17–18 |  | 3/3 | 1/13 |
| 18–19 | 1/1 | 1/1 | 1/9 |
| 19–20 |  | 3/3 | 0/7 |
| 20 or more |  | 8/8 | 23/547 |

**Example mismatches** (time in minutes from the period start; caller ids as in events.csv)

| Component | Day | Period | Time | What differed |
|---|---|---|---|---|
| C1 start or wait | 16 | 11 | 13.813 | real: agent 3 starts caller 183; model: no caller starts |
| C1 start or wait | 16 | 11 | 26.971 | real: agent 3 starts caller 192; model: no caller starts |
| C1 start or wait | 16 | 12 | 12.046 | real: agent 3 starts caller 202; model: no caller starts |
| C1 start or wait | 16 | 12 | 17.855 | real: agent 3 starts caller 207; model: no caller starts |
| C1 start or wait | 16 | 12 | 23.646 | real: agent 3 starts caller 214; model: no caller starts |
| C1 start or wait | 16 | 13 | 5.683 | real: agent 3 starts caller 222; model: no caller starts |

### Part 2. Input models: subtrace-conditional

Test: univariate W1. Data: days 16–30 (held out), 240 periods. Runs per period and configuration: 50. p-values: calibrated null from 20 refits of fit.py; Holm-adjusted across the tested configurations for each output.

W measures how far the PIT values are from uniform. Compare it with "95% if correct", the value W stays below 95% of the time when the model is right.

| Configuration | Output | W | 95% if correct | p-value (Holm) | Mean PIT |
|---|---|---|---|---|---|
| all simulated | y1 | 0.096 | 0.045 | **0.003** | 0.40 |
| all simulated | y2 | 0.071 | 0.042 | **0.003** | 0.43 |
| all simulated | y3 | 0.104 | 0.040 | **0.003** | 0.40 |
| all simulated | y4 | 0.090 | 0.052 | **0.003** | 0.41 |
| arrivals sim, service hist | y1 | 0.072 | 0.049 | **0.003** | 0.43 |
| arrivals sim, service hist | y2 | 0.141 | 0.046 | **0.003** | 0.64 |
| arrivals sim, service hist | y3 | 0.068 | 0.046 | **0.003** | 0.43 |
| arrivals sim, service hist | y4 | 0.067 | 0.050 | **0.013** | 0.43 |
| arrivals hist, service sim | y1 | 0.121 | 0.047 | **0.003** | 0.38 |
| arrivals hist, service sim | y2 | 0.065 | 0.041 | **0.003** | 0.44 |
| arrivals hist, service sim | y3 | 0.095 | 0.043 | **0.003** | 0.41 |
| arrivals hist, service sim | y4 | 0.118 | 0.049 | **0.003** | 0.38 |

Mean PIT: about 0.5 if the model is right; above 0.5, the model underpredicts that output; below 0.5, it overpredicts.

**Importance scores** (shares, sum to 1; read with the W values):

| Output | Arrivals | Service | Logic |
|---|---|---|---|
| y1 | 0.11 | 0.03 | 0.86 |
| y2 | 0.00 | 0.22 | 0.77 |
| y3 | 0.03 | 0.18 | 0.80 |
| y4 | 0.14 | 0.03 | 0.83 |

### Part 3. Input streams, checked directly

Each recorded input stream is compared with what the model itself generates for it: the model was run 20 times from every recorded state with all inputs simulated. Arrivals: the number per period of the day (Poisson test), the gaps between consecutive arrivals within a period; service: the requirements of the callers each server starts, all together and by group (two-sample Kolmogorov-Smirnov). p-values are Holm-adjusted across all streams. The logic does not enter this part, so it can be read even when Part 1 shows mismatches.

**Arrivals per period:** 16 periods, 1 rejected: arrivals, period 5 recorded 0.7089/min, model 0.5889/min (p 0.024).

| Stream | Recorded | Model | Mean (recorded / model) | 10th percentile | Median | 90th percentile | KS D | p-value (Holm) |
|---|---|---|---|---|---|---|---|---|
| arrivals: gap between consecutive arrivals in a period (min) | 3620 | 74021 | 1.717 / 1.686 | 0.18 / 0.167 | 1.15 / 1.115 | 4.026 / 3.924 | 0.0217 | 1.000 |
| service, agent 1 | 1803 | 34799 | 3.016 / 3.305 | 1.486 / 1.455 | 2.656 / 2.872 | 5.075 / 5.683 | 0.0745 | **0.000** |
| service, agent 2 | 1564 | 31052 | 2.987 / 3.294 | 1.41 / 1.469 | 2.647 / 2.878 | 4.786 / 5.639 | 0.0714 | **0.000** |
| service, agent 3 | 492 | 12551 | 5.98 / 3.301 | 2.91 / 1.456 | 5.46 / 2.906 | 9.412 / 5.616 | 0.4742 | **0.000** |

