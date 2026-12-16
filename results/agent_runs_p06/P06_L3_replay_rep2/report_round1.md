## Validation results (round1)

Data: days 1–15.

### Part 1. Logic: step replay

Every instant with a real event was replayed: the simulator was started in the recorded state just before it, with the recorded inputs, and run to the next recorded event. Steps: 9132; steps with a mismatch: 642.

| Component | Decisions checked | Mismatches |
|---|---|---|
| C1 start or idle | 6811 | 0 |
| C2 type choice | 1091 | **257** |
| C3 order within Premium | 1838 | **385** |
| C4 order within Standard | 2736 | 0 |
| C5 which agent | 4574 | 0 |
| timing | 9132 (steps checked) | 0 |
| state bookkeeping | 9132 (steps checked) | 0 |

C2 is a decision only when both types are waiting. C3 and C4 count the starts of each type. Timing and bookkeeping are checked only in steps where every decision matched.

**C2 type choice: how often a Standard customer was taken when both types were waiting**, by each quantity in the state

| Premium waiting | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 1 | 455 | 118 | 45 | **73** |
| 2 | 190 | 66 | 20 | **46** |
| 3 | 147 | 79 | 35 | **44** |
| 4 | 77 | 45 | 25 | **20** |
| 5 | 82 | 46 | 18 | **28** |
| 6 | 37 | 19 | 8 | **11** |
| 7 | 39 | 26 | 12 | **14** |
| 8 | 11 | 5 | 2 | **3** |
| 9 | 10 | 5 | 2 | **3** |
| 10 | 19 | 13 | 6 | **7** |
| 11 | 14 | 8 | 3 | **5** |
| 12 | 2 | 0 | 0 | 0 |
| 13 | 4 | 2 | 2 | 0 |
| 14 | 4 | 3 | 0 | **3** |

| Standard waiting | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 1 | 322 | 30 | 22 | **8** |
| 2 | 317 | 103 | 34 | **69** |
| 3 | 241 | 132 | 42 | **90** |
| 4 | 131 | 95 | 33 | **62** |
| 5 | 55 | 50 | 27 | **23** |
| 6 | 16 | 16 | 11 | **5** |
| 7 | 5 | 5 | 5 | 0 |
| 8 | 1 | 1 | 1 | 0 |
| 9 | 2 | 2 | 2 | 0 |
| 10 | 1 | 1 | 1 | 0 |

| longest Premium wait (min) | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0.0–0.5 | 137 | 21 | 7 | **14** |
| 0.5–1.0 | 123 | 17 | 3 | **14** |
| 1.0–1.5 | 97 | 17 | 5 | **12** |
| 1.5–2.0 | 80 | 26 | 10 | **16** |
| 2.0–2.5 | 51 | 21 | 5 | **16** |
| 2.5–3.0 | 52 | 26 | 6 | **20** |
| 3.0–3.5 | 46 | 21 | 7 | **14** |
| 3.5–4.0 | 25 | 14 | 5 | **9** |
| 4.0–4.5 | 37 | 18 | 8 | **10** |
| 4.5–5.0 | 30 | 16 | 8 | **8** |
| 5.0–5.5 | 26 | 16 | 9 | **7** |
| 5.5–6.0 | 25 | 13 | 6 | **7** |
| 6.0–6.5 | 30 | 19 | 11 | **8** |
| 6.5–7.0 | 17 | 5 | 5 | 0 |
| 7.0–7.5 | 27 | 18 | 9 | **9** |
| 7.5–8.0 | 17 | 7 | 4 | **3** |
| 8.0–8.5 | 16 | 10 | 5 | **5** |
| 8.5–9.0 | 23 | 14 | 8 | **6** |
| 9.0–9.5 | 10 | 7 | 5 | **2** |
| 9.5–10.0 | 12 | 6 | 5 | **1** |
| 10.0–10.5 | 11 | 7 | 2 | **5** |
| 10.5–11.0 | 15 | 8 | 1 | **7** |
| 11.0–11.5 | 7 | 5 | 1 | **4** |
| 11.5–12.0 | 16 | 10 | 2 | **8** |
| 12.0–12.5 | 13 | 9 | 6 | **3** |
| 12.5–13.0 | 15 | 7 | 2 | **5** |
| 13.0–13.5 | 13 | 7 | 2 | **5** |
| 13.5–14.0 | 6 | 2 | 2 | 0 |
| 14.0–14.5 | 12 | 6 | 3 | **3** |
| 14.5–15.0 | 6 | 3 | 2 | **1** |
| 15.0–15.5 | 6 | 4 | 1 | **3** |
| 15.5–16.0 | 5 | 2 | 1 | **1** |
| 16.0–16.5 | 7 | 7 | 6 | **1** |
| 16.5–17.0 | 7 | 7 | 3 | **4** |
| 17.0–17.5 | 9 | 4 | 0 | **4** |
| 17.5–18.0 | 6 | 3 | 0 | **3** |
| 18.0–18.5 | 7 | 5 | 2 | **3** |
| 18.5–19.0 | 3 | 2 | 1 | **1** |
| 19.0–19.5 | 3 | 1 | 0 | **1** |
| 19.5–20.0 | 4 | 3 | 1 | **2** |
| 20.0–20.5 | 2 | 1 | 0 | **1** |
| 20.5–21.0 | 2 | 0 | 0 | 0 |
| 21.0–21.5 | 1 | 1 | 1 | 0 |
| 21.5–22.0 | 4 | 2 | 1 | **1** |
| 23.0–23.5 | 2 | 2 | 2 | 0 |
| 23.5–24.0 | 4 | 3 | 2 | **1** |
| 24.0–24.5 | 1 | 0 | 0 | 0 |
| 25.0–25.5 | 2 | 0 | 0 | 0 |
| 26.0–26.5 | 3 | 2 | 1 | **1** |
| 26.5–27.0 | 2 | 1 | 0 | **1** |
| 27.0–27.5 | 5 | 2 | 0 | **2** |
| 27.5–28.0 | 1 | 1 | 1 | 0 |
| 28.0–28.5 | 3 | 2 | 0 | **2** |
| 29.0–29.5 | 3 | 2 | 1 | **1** |
| 30.5–31.0 | 2 | 2 | 0 | **2** |
| 31.0–31.5 | 1 | 0 | 0 | 0 |
| 32.5–33.0 | 1 | 0 | 0 | 0 |

| longest Standard wait (min) | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0.0–0.5 | 58 | 0 | 0 | 0 |
| 0.5–1.0 | 75 | 0 | 0 | 0 |
| 1.0–1.5 | 85 | 0 | 0 | 0 |
| 1.5–2.0 | 89 | 0 | 0 | 0 |
| 2.0–2.5 | 94 | 0 | 0 | 0 |
| 2.5–3.0 | 106 | 5 | 0 | **5** |
| 3.0–3.5 | 98 | 12 | 0 | **12** |
| 3.5–4.0 | 113 | 64 | 0 | **64** |
| 4.0–4.5 | 121 | 102 | 0 | **102** |
| 4.5–5.0 | 74 | 74 | 0 | **74** |
| 5.0–5.5 | 69 | 69 | 69 | 0 |
| 5.5–6.0 | 39 | 39 | 39 | 0 |
| 6.0–6.5 | 26 | 26 | 26 | 0 |
| 6.5–7.0 | 13 | 13 | 13 | 0 |
| 7.0–7.5 | 10 | 10 | 10 | 0 |
| 7.5–8.0 | 9 | 9 | 9 | 0 |
| 8.0–8.5 | 5 | 5 | 5 | 0 |
| 8.5–9.0 | 4 | 4 | 4 | 0 |
| 9.0–9.5 | 1 | 1 | 1 | 0 |
| 9.5–10.0 | 2 | 2 | 2 | 0 |

**C2 by two quantities.** Of all pairs of these quantities, Standard waiting and longest Standard wait (min) together predict the real choices best (95.6% on days not used to fit the cells). Each cell: real Standard / decisions, and model Standard if different.

| longest Standard wait (min) \ Standard waiting | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|
| 0.0–0.5 | 0/50 | 0/8 |  |  |  |  |  |  |  |  |
| 0.5–1.0 | 0/54 | 0/11 | 0/9 | 0/1 |  |  |  |  |  |  |
| 1.0–1.5 | 0/50 | 0/23 | 0/10 | 0/2 |  |  |  |  |  |  |
| 1.5–2.0 | 0/36 | 0/29 | 0/13 | 0/11 |  |  |  |  |  |  |
| 2.0–2.5 | 0/31 | 0/31 | 0/17 | 0/10 | 0/5 |  |  |  |  |  |
| 2.5–3.0 | 0/19 | 0/34 | 0/36 | 0/12 | 5/5 (model **0**) |  |  |  |  |  |
| 3.0–3.5 | 0/21 | 0/41 | 0/24 | 8/8 (model **0**) | 2/2 (model **0**) | 2/2 (model **0**) |  |  |  |  |
| 3.5–4.0 | 0/12 | 0/37 | 34/34 (model **0**) | 22/22 (model **0**) | 7/7 (model **0**) | 1/1 (model **0**) |  |  |  |  |
| 4.0–4.5 | 0/19 | 46/46 (model **0**) | 31/31 (model **0**) | 18/18 (model **0**) | 7/7 (model **0**) |  |  |  |  |  |
| 4.5–5.0 | 8/8 (model **0**) | 23/23 (model **0**) | 25/25 (model **0**) | 14/14 (model **0**) | 2/2 (model **0**) | 2/2 (model **0**) |  |  |  |  |
| 5.0–5.5 | 11/11 | 18/18 | 19/19 | 13/13 | 2/2 | 2/2 | 2/2 |  | 1/1 | 1/1 |
| 5.5–6.0 | 3/3 | 6/6 | 11/11 | 7/7 | 10/10 | 2/2 |  |  |  |  |
| 6.0–6.5 | 6/6 | 5/5 | 7/7 | 1/1 | 3/3 | 3/3 | 1/1 |  |  |  |
| 6.5–7.0 | 2/2 | 1/1 | 3/3 | 2/2 | 3/3 | 1/1 |  | 1/1 |  |  |
| 7.0–7.5 |  | 2/2 |  | 2/2 | 3/3 | 1/1 | 1/1 |  | 1/1 |  |
| 7.5–8.0 |  | 1/1 |  | 3/3 | 3/3 | 1/1 | 1/1 |  |  |  |
| 8.0–8.5 |  |  |  | 2/2 | 2/2 | 1/1 |  |  |  |  |
| 8.5–9.0 |  | 1/1 | 1/1 | 2/2 |  |  |  |  |  |  |
| 9.0–9.5 |  |  | 1/1 |  |  |  |  |  |  |  |
| 9.5–10.0 |  |  |  | 1/1 | 1/1 |  |  |  |  |  |

**C3 order within Premium: place in its own line of the Premium customer taken** (1 = waited longest)

| Place | Real | Model |
|---|---|---|
| 1 | 1838 | 1453 |
| 2 | 0 | 162 |
| 3 | 0 | 82 |
| 4 | 0 | 39 |
| 5 | 0 | 37 |
| 6 | 0 | 20 |
| 7 | 0 | 14 |
| 8 | 0 | 6 |
| 9 | 0 | 5 |
| 10 | 0 | 7 |
| 11 | 0 | 6 |
| 12 | 0 | 3 |
| 13 | 0 | 3 |
| 14 | 0 | 1 |

**Example mismatches** (time in minutes from the period start; ids as in events.csv; waits in minutes at that instant)

| Component | Day | Period | Time | Premium waiting (longest wait) | Standard waiting (longest wait) | What differed |
|---|---|---|---|---|---|---|
| C2 type choice | 1 | 4 | 6.885 | 1 (0.57) | 5 (2.64) | real: agent 1 starts Standard customer 5; model: agent 1 starts Premium customer 12 |
| C2 type choice | 1 | 4 | 20.724 | 9 (12.15) | 3 (4.74) | real: agent 2 starts Standard customer 22; model: agent 2 starts Premium customer 27 |
| C2 type choice | 1 | 4 | 24.088 | 10 (10.12) | 4 (4.46) | real: agent 2 starts Standard customer 26; model: agent 2 starts Premium customer 31 |
| C2 type choice | 1 | 4 | 24.767 | 9 (10.61) | 4 (3.98) | real: agent 3 starts Standard customer 29; model: agent 3 starts Premium customer 31 |
| C2 type choice | 1 | 4 | 25.721 | 10 (11.56) | 3 (4.55) | real: agent 1 starts Standard customer 30; model: agent 1 starts Premium customer 34 |
| C2 type choice | 1 | 5 | 4.177 | 10 (18.49) | 2 (4.95) | real: agent 3 starts Standard customer -13; model: agent 3 starts Premium customer 2 |
| C3 order within Premium | 1 | 3 | 5.903 | 2 (1.20) | 2 (1.23) | real: agent 1 starts Premium customer 5; model: agent 1 starts Premium customer 6 |
| C3 order within Premium | 1 | 4 | 6.462 | 2 (0.61) | 5 (2.21) | real: agent 2 starts Premium customer 11; model: agent 2 starts Premium customer 12 |
| C3 order within Premium | 1 | 4 | 22.451 | 11 (13.88) | 3 (2.82) | real: agent 3 starts Premium customer 14; model: agent 3 starts Premium customer 31 |

### Part 2. Input models: subtrace-conditional

Test: univariate W1. Data: days 1–15, 240 periods. Runs per period and configuration: 50. p-values: calibrated null from 20 refits of fit.py; Holm-adjusted across the tested configurations for each output. Full replay (all inputs historical) is not tested.

W measures how far the PIT values are from uniform. Compare it with "95% if correct", the value W stays below 95% of the time when the model is right.

| Configuration | Output | W | 95% if correct | p-value (Holm) | Mean PIT |
|---|---|---|---|---|---|
| all simulated | y1 | 0.018 | 0.037 | 0.969 | 0.52 |
| all simulated | y2 | 0.035 | 0.040 | 0.285 | 0.47 |
| Premium arrivals sim, Standard arrivals sim, service hist | y1 | 0.042 | 0.038 | 0.180 | 0.54 |
| Premium arrivals sim, Standard arrivals sim, service hist | y2 | 0.018 | 0.039 | 0.508 | 0.49 |
| Premium arrivals sim, Standard arrivals hist, service sim | y1 | 0.026 | 0.041 | 0.833 | 0.52 |
| Premium arrivals sim, Standard arrivals hist, service sim | y2 | 0.054 | 0.047 | 0.145 | 0.46 |
| Premium arrivals sim, Standard arrivals hist, service hist | y1 | 0.029 | 0.035 | 0.599 | 0.53 |
| Premium arrivals sim, Standard arrivals hist, service hist | y2 | 0.042 | 0.036 | 0.120 | 0.46 |
| Premium arrivals hist, Standard arrivals sim, service sim | y1 | 0.017 | 0.040 | 0.969 | 0.51 |
| Premium arrivals hist, Standard arrivals sim, service sim | y2 | 0.044 | 0.046 | 0.236 | 0.47 |
| Premium arrivals hist, Standard arrivals sim, service hist | y1 | 0.067 | 0.041 | 0.021 | 0.57 |
| Premium arrivals hist, Standard arrivals sim, service hist | y2 | 0.032 | 0.043 | 0.324 | 0.47 |
| Premium arrivals hist, Standard arrivals hist, service sim | y1 | 0.032 | 0.038 | 0.599 | 0.50 |
| Premium arrivals hist, Standard arrivals hist, service sim | y2 | 0.073 | 0.042 | 0.007 | 0.46 |

Mean PIT: about 0.5 if the model is right; above 0.5, the model underpredicts that output; below 0.5, it overpredicts.

**Importance scores** (shares, sum to 1; read with the W values):

| Output | Premium arrivals | Standard arrivals | Service | Logic |
|---|---|---|---|---|
| y1 | 0.17 | 0.02 | 0.42 | 0.40 |
| y2 | 0.15 | 0.27 | 0.10 | 0.48 |
