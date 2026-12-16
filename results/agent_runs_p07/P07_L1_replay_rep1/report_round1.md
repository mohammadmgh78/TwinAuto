## Validation results (round1)

Data: days 1–15.

### Part 1. Logic: step replay

Every instant with a real event was replayed: the simulator was started in the recorded state just before it, with the recorded inputs, and run to the next recorded event. Steps: 9390; steps with a mismatch: 143.

| Component | Decisions checked | Mismatches |
|---|---|---|
| C1 start or idle | 7229 | 0 |
| C2 type choice | 1335 | **143** |
| C3 order within Premium | 1843 | 0 |
| C4 order within Standard | 2859 | 0 |
| C5 which agent | 4702 | 0 |
| timing | 9390 (steps checked) | 0 |
| state bookkeeping | 9390 (steps checked) | 0 |

C2 is a decision only when both types are waiting. C3 and C4 count the starts of each type. Timing and bookkeeping are checked only in steps where every decision matched.

**C2 type choice: how often a Standard customer was taken when both types were waiting**, by each quantity of the queue and by generic quantities of the day so far (time since the last event of each kind; number of events of one kind since the last of another)

| Premium waiting | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 1 | 533 | 153 | 89 | **64** |
| 2 | 281 | 107 | 82 | **25** |
| 3 | 144 | 77 | 62 | **15** |
| 4 | 88 | 52 | 41 | **11** |
| 5 | 65 | 42 | 33 | **9** |
| 6 | 61 | 32 | 26 | **6** |
| 7 | 53 | 35 | 33 | **2** |
| 8 | 30 | 17 | 14 | **3** |
| 9 | 23 | 11 | 7 | **4** |
| 10 | 11 | 5 | 5 | 0 |
| 11 | 14 | 10 | 8 | **2** |
| 12 | 7 | 5 | 4 | **1** |
| 13 | 12 | 9 | 8 | **1** |
| 14 | 9 | 7 | 7 | 0 |
| 15 | 4 | 3 | 3 | 0 |

| Standard waiting | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 1 | 346 | 43 | 18 | **25** |
| 2 | 305 | 88 | 47 | **41** |
| 3 | 258 | 115 | 85 | **30** |
| 4 | 165 | 111 | 86 | **25** |
| 5 | 117 | 84 | 70 | **14** |
| 6 | 73 | 56 | 49 | **7** |
| 7 | 33 | 31 | 30 | **1** |
| 8 | 27 | 26 | 26 | 0 |
| 9 | 10 | 10 | 10 | 0 |
| 10 | 1 | 1 | 1 | 0 |

| longest Premium wait (min) | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0.0–0.5 | 144 | 13 | 2 | **11** |
| 0.5–1.0 | 157 | 31 | 19 | **12** |
| 1.0–1.5 | 131 | 34 | 19 | **15** |
| 1.5–2.0 | 89 | 25 | 13 | **12** |
| 2.0–2.5 | 92 | 39 | 26 | **13** |
| 2.5–3.0 | 60 | 22 | 16 | **6** |
| 3.0–3.5 | 44 | 27 | 21 | **6** |
| 3.5–4.0 | 28 | 18 | 13 | **5** |
| 4.0–4.5 | 39 | 22 | 17 | **5** |
| 4.5–5.0 | 30 | 19 | 13 | **6** |
| 5.0–5.5 | 38 | 22 | 19 | **3** |
| 5.5–6.0 | 35 | 14 | 9 | **5** |
| 6.0–6.5 | 20 | 16 | 13 | **3** |
| 6.5–7.0 | 23 | 12 | 9 | **3** |
| 7.0–7.5 | 22 | 14 | 11 | **3** |
| 7.5–8.0 | 23 | 15 | 12 | **3** |
| 8.0–8.5 | 18 | 5 | 4 | **1** |
| 8.5–9.0 | 16 | 10 | 10 | 0 |
| 9.0–9.5 | 21 | 15 | 9 | **6** |
| 9.5–10.0 | 9 | 5 | 5 | 0 |
| 10.0–10.5 | 12 | 7 | 6 | **1** |
| 10.5–11.0 | 9 | 5 | 5 | 0 |
| 11.0–11.5 | 20 | 10 | 9 | **1** |
| 11.5–12.0 | 20 | 17 | 15 | **2** |
| 12.0–12.5 | 15 | 10 | 9 | **1** |
| 12.5–13.0 | 8 | 6 | 6 | 0 |
| 13.0–13.5 | 20 | 12 | 9 | **3** |
| 13.5–14.0 | 14 | 7 | 7 | 0 |
| 14.0–14.5 | 13 | 11 | 10 | **1** |
| 14.5–15.0 | 13 | 9 | 9 | 0 |
| 15.0–15.5 | 7 | 6 | 5 | **1** |
| 15.5–16.0 | 11 | 8 | 7 | **1** |
| 16.0–16.5 | 5 | 3 | 3 | 0 |
| 16.5–17.0 | 5 | 3 | 3 | 0 |
| 17.0–17.5 | 3 | 2 | 2 | 0 |
| 17.5–18.0 | 6 | 5 | 4 | **1** |
| 18.0–18.5 | 2 | 2 | 2 | 0 |
| 18.5–19.0 | 3 | 2 | 1 | **1** |
| 19.0–19.5 | 9 | 7 | 6 | **1** |
| 19.5–20.0 | 4 | 1 | 1 | 0 |
| 20.0–20.5 | 10 | 6 | 6 | 0 |
| 20.5–21.0 | 6 | 1 | 1 | 0 |
| 21.0–21.5 | 4 | 2 | 1 | **1** |
| 21.5–22.0 | 7 | 5 | 4 | **1** |
| 22.0–22.5 | 6 | 3 | 3 | 0 |
| 22.5–23.0 | 5 | 4 | 4 | 0 |
| 23.0–23.5 | 3 | 3 | 2 | **1** |
| 23.5–24.0 | 4 | 3 | 2 | **1** |
| 24.0–24.5 | 7 | 5 | 4 | **1** |
| 24.5–25.0 | 4 | 2 | 2 | 0 |
| 25.0–25.5 | 2 | 1 | 1 | 0 |
| 25.5–26.0 | 6 | 3 | 2 | **1** |
| 26.0–26.5 | 3 | 1 | 1 | 0 |
| 26.5–27.0 | 4 | 3 | 2 | **1** |
| 27.5–28.0 | 2 | 1 | 1 | 0 |
| 28.0–28.5 | 1 | 0 | 0 | 0 |
| 28.5–29.0 | 1 | 1 | 1 | 0 |
| 29.5–30.0 | 1 | 1 | 1 | 0 |
| 30.5–31.0 | 1 | 1 | 1 | 0 |
| 31.0–31.5 | 1 | 1 | 1 | 0 |
| 34.0–34.5 | 2 | 2 | 2 | 0 |
| 34.5–35.0 | 1 | 1 | 0 | **1** |
| 35.5–36.0 | 1 | 0 | 0 | 0 |
| 36.0–36.5 | 2 | 1 | 0 | **1** |
| 36.5–37.0 | 4 | 2 | 1 | **1** |
| 37.0–37.5 | 1 | 0 | 0 | 0 |
| 37.5–38.0 | 1 | 0 | 0 | 0 |
| 38.0–38.5 | 3 | 0 | 0 | 0 |
| 38.5–39.0 | 1 | 0 | 0 | 0 |
| 39.5–40.0 | 1 | 1 | 0 | **1** |
| 40.0–40.5 | 1 | 0 | 0 | 0 |
| 40.5–41.0 | 1 | 0 | 0 | 0 |

| longest Standard wait (min) | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0.0–0.5 | 62 | 0 | 0 | 0 |
| 0.5–1.0 | 89 | 0 | 0 | 0 |
| 1.0–1.5 | 86 | 1 | 0 | **1** |
| 1.5–2.0 | 79 | 1 | 0 | **1** |
| 2.0–2.5 | 86 | 5 | 0 | **5** |
| 2.5–3.0 | 92 | 4 | 0 | **4** |
| 3.0–3.5 | 110 | 12 | 0 | **12** |
| 3.5–4.0 | 94 | 25 | 0 | **25** |
| 4.0–4.5 | 107 | 40 | 0 | **40** |
| 4.5–5.0 | 108 | 55 | 0 | **55** |
| 5.0–5.5 | 108 | 108 | 108 | 0 |
| 5.5–6.0 | 108 | 108 | 108 | 0 |
| 6.0–6.5 | 59 | 59 | 59 | 0 |
| 6.5–7.0 | 51 | 51 | 51 | 0 |
| 7.0–7.5 | 39 | 39 | 39 | 0 |
| 7.5–8.0 | 17 | 17 | 17 | 0 |
| 8.0–8.5 | 17 | 17 | 17 | 0 |
| 8.5–9.0 | 15 | 15 | 15 | 0 |
| 9.0–9.5 | 3 | 3 | 3 | 0 |
| 9.5–10.0 | 2 | 2 | 2 | 0 |
| 10.0–10.5 | 3 | 3 | 3 | 0 |

| time since the last Premium arrival (min) | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0.0–0.5 | 314 | 97 | 66 | **31** |
| 0.5–1.0 | 286 | 97 | 73 | **24** |
| 1.0–1.5 | 183 | 78 | 57 | **21** |
| 1.5–2.0 | 135 | 57 | 37 | **20** |
| 2.0–2.5 | 98 | 50 | 39 | **11** |
| 2.5–3.0 | 87 | 41 | 30 | **11** |
| 3.0–3.5 | 48 | 33 | 27 | **6** |
| 3.5–4.0 | 38 | 23 | 19 | **4** |
| 4.0–4.5 | 23 | 14 | 13 | **1** |
| 4.5–5.0 | 22 | 16 | 14 | **2** |
| 5.0–5.5 | 27 | 13 | 11 | **2** |
| 5.5–6.0 | 12 | 7 | 4 | **3** |
| 6.0–6.5 | 8 | 4 | 3 | **1** |
| 6.5–7.0 | 5 | 4 | 4 | 0 |
| 7.0–7.5 | 8 | 5 | 4 | **1** |
| 7.5–8.0 | 5 | 2 | 2 | 0 |
| 8.0–8.5 | 5 | 4 | 2 | **2** |
| 8.5–9.0 | 5 | 2 | 2 | 0 |
| 9.0–9.5 | 3 | 2 | 0 | **2** |
| 9.5–10.0 | 4 | 4 | 4 | 0 |
| 10 or more | 19 | 12 | 11 | **1** |

| time since the last Standard arrival (min) | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0.0–0.5 | 353 | 123 | 95 | **28** |
| 0.5–1.0 | 267 | 105 | 84 | **21** |
| 1.0–1.5 | 198 | 76 | 54 | **22** |
| 1.5–2.0 | 153 | 64 | 51 | **13** |
| 2.0–2.5 | 105 | 52 | 34 | **18** |
| 2.5–3.0 | 71 | 28 | 22 | **6** |
| 3.0–3.5 | 66 | 32 | 18 | **14** |
| 3.5–4.0 | 42 | 23 | 20 | **3** |
| 4.0–4.5 | 33 | 20 | 13 | **7** |
| 4.5–5.0 | 22 | 17 | 6 | **11** |
| 5.0–5.5 | 10 | 10 | 10 | 0 |
| 5.5–6.0 | 7 | 7 | 7 | 0 |
| 6.0–6.5 | 5 | 5 | 5 | 0 |
| 6.5–7.0 | 3 | 3 | 3 | 0 |

| time since the last Premium start (min) | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0.0–0.5 | 147 | 44 | 9 | **35** |
| 0.5–1.0 | 166 | 57 | 16 | **41** |
| 1.0–1.5 | 157 | 68 | 38 | **30** |
| 1.5–2.0 | 165 | 63 | 43 | **20** |
| 2.0–2.5 | 145 | 51 | 39 | **12** |
| 2.5–3.0 | 123 | 49 | 45 | **4** |
| 3.0–3.5 | 61 | 23 | 23 | 0 |
| 3.5–4.0 | 58 | 26 | 25 | **1** |
| 4.0–4.5 | 39 | 22 | 22 | 0 |
| 4.5–5.0 | 40 | 20 | 20 | 0 |
| 5.0–5.5 | 29 | 15 | 15 | 0 |
| 5.5–6.0 | 19 | 12 | 12 | 0 |
| 6.0–6.5 | 24 | 15 | 15 | 0 |
| 6.5–7.0 | 22 | 17 | 17 | 0 |
| 7.0–7.5 | 15 | 6 | 6 | 0 |
| 7.5–8.0 | 15 | 10 | 10 | 0 |
| 8.0–8.5 | 10 | 6 | 6 | 0 |
| 8.5–9.0 | 16 | 8 | 8 | 0 |
| 9.0–9.5 | 8 | 6 | 6 | 0 |
| 9.5–10.0 | 6 | 5 | 5 | 0 |
| 10 or more | 70 | 42 | 42 | 0 |

| time since the last Standard start (min) | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0.0–0.5 | 197 | 85 | 84 | **1** |
| 0.5–1.0 | 219 | 83 | 77 | **6** |
| 1.0–1.5 | 201 | 91 | 77 | **14** |
| 1.5–2.0 | 233 | 91 | 70 | **21** |
| 2.0–2.5 | 151 | 62 | 43 | **19** |
| 2.5–3.0 | 105 | 40 | 28 | **12** |
| 3.0–3.5 | 77 | 28 | 15 | **13** |
| 3.5–4.0 | 51 | 28 | 14 | **14** |
| 4.0–4.5 | 35 | 20 | 6 | **14** |
| 4.5–5.0 | 25 | 14 | 2 | **12** |
| 5.0–5.5 | 13 | 10 | 3 | **7** |
| 5.5–6.0 | 6 | 2 | 1 | **1** |
| 6.0–6.5 | 6 | 3 | 0 | **3** |
| 6.5–7.0 | 6 | 2 | 1 | **1** |
| 7.0–7.5 | 4 | 2 | 1 | **1** |
| 7.5–8.0 | 1 | 0 | 0 | 0 |
| 8.0–8.5 | 3 | 2 | 0 | **2** |
| 9.0–9.5 | 2 | 2 | 0 | **2** |

| time since the last Premium completion (min) | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0.0–0.5 | 601 | 245 | 148 | **97** |
| 0.5–1.0 | 78 | 25 | 18 | **7** |
| 1.0–1.5 | 95 | 48 | 38 | **10** |
| 1.5–2.0 | 86 | 35 | 30 | **5** |
| 2.0–2.5 | 74 | 33 | 30 | **3** |
| 2.5–3.0 | 58 | 21 | 18 | **3** |
| 3.0–3.5 | 45 | 19 | 16 | **3** |
| 3.5–4.0 | 43 | 24 | 21 | **3** |
| 4.0–4.5 | 31 | 14 | 12 | **2** |
| 4.5–5.0 | 26 | 13 | 11 | **2** |
| 5.0–5.5 | 17 | 9 | 9 | 0 |
| 5.5–6.0 | 28 | 14 | 13 | **1** |
| 6.0–6.5 | 18 | 7 | 7 | 0 |
| 6.5–7.0 | 16 | 9 | 8 | **1** |
| 7.0–7.5 | 11 | 4 | 4 | 0 |
| 7.5–8.0 | 24 | 9 | 6 | **3** |
| 8.0–8.5 | 7 | 1 | 1 | 0 |
| 8.5–9.0 | 12 | 8 | 6 | **2** |
| 9.0–9.5 | 4 | 1 | 1 | 0 |
| 9.5–10.0 | 5 | 2 | 2 | 0 |
| 10 or more | 56 | 24 | 23 | **1** |

| time since the last Standard completion (min) | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0.0–0.5 | 898 | 381 | 311 | **70** |
| 0.5–1.0 | 83 | 25 | 13 | **12** |
| 1.0–1.5 | 59 | 26 | 15 | **11** |
| 1.5–2.0 | 82 | 39 | 23 | **16** |
| 2.0–2.5 | 73 | 35 | 22 | **13** |
| 2.5–3.0 | 45 | 21 | 12 | **9** |
| 3.0–3.5 | 25 | 8 | 7 | **1** |
| 3.5–4.0 | 18 | 9 | 5 | **4** |
| 4.0–4.5 | 15 | 6 | 4 | **2** |
| 4.5–5.0 | 9 | 3 | 2 | **1** |
| 5.0–5.5 | 5 | 4 | 4 | 0 |
| 5.5–6.0 | 7 | 3 | 2 | **1** |
| 6.0–6.5 | 4 | 1 | 0 | **1** |
| 6.5–7.0 | 2 | 1 | 1 | 0 |
| 7.0–7.5 | 3 | 2 | 1 | **1** |
| 7.5–8.0 | 1 | 0 | 0 | 0 |
| 8.0–8.5 | 2 | 1 | 0 | **1** |
| 8.5–9.0 | 1 | 0 | 0 | 0 |
| 9.0–9.5 | 1 | 0 | 0 | 0 |
| 10 or more | 2 | 0 | 0 | 0 |

| Premium arrivals since the last Standard arrival | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 709 | 320 | 250 | **70** |
| 1 | 384 | 140 | 98 | **42** |
| 2 | 165 | 63 | 46 | **17** |
| 3 | 48 | 26 | 20 | **6** |
| 4 | 22 | 10 | 2 | **8** |
| 5 | 5 | 4 | 4 | 0 |
| 6 | 1 | 1 | 1 | 0 |
| 7 | 1 | 1 | 1 | 0 |

| Premium arrivals since the last Premium start | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 447 | 190 | 104 | **86** |
| 1 | 511 | 171 | 119 | **52** |
| 2 | 229 | 104 | 100 | **4** |
| 3 | 84 | 55 | 55 | 0 |
| 4 | 30 | 23 | 22 | **1** |
| 5 | 16 | 9 | 9 | 0 |
| 6 | 13 | 11 | 11 | 0 |
| 7 | 4 | 2 | 2 | 0 |
| 8 | 1 | 0 | 0 | 0 |

| Premium arrivals since the last Standard start | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 545 | 285 | 247 | **38** |
| 1 | 371 | 140 | 110 | **30** |
| 2 | 224 | 73 | 44 | **29** |
| 3 | 119 | 35 | 14 | **21** |
| 4 | 50 | 15 | 3 | **12** |
| 5 | 18 | 11 | 2 | **9** |
| 6 | 5 | 3 | 1 | **2** |
| 7 | 2 | 2 | 1 | **1** |
| 8 | 1 | 1 | 0 | **1** |

| Premium arrivals since the last Premium completion | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 768 | 340 | 228 | **112** |
| 1 | 242 | 99 | 87 | **12** |
| 2 | 200 | 75 | 63 | **12** |
| 3 | 73 | 25 | 20 | **5** |
| 4 | 32 | 16 | 15 | **1** |
| 5 | 9 | 3 | 3 | 0 |
| 6 | 8 | 5 | 4 | **1** |
| 8 | 1 | 0 | 0 | 0 |
| 9 | 1 | 1 | 1 | 0 |
| 10 or more | 1 | 1 | 1 | 0 |

| Premium arrivals since the last Standard completion | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 1015 | 443 | 351 | **92** |
| 1 | 182 | 76 | 45 | **31** |
| 2 | 73 | 25 | 15 | **10** |
| 3 | 37 | 12 | 7 | **5** |
| 4 | 16 | 4 | 2 | **2** |
| 5 | 9 | 4 | 2 | **2** |
| 6 | 1 | 0 | 0 | 0 |
| 7 | 2 | 1 | 0 | **1** |

| Standard arrivals since the last Premium arrival | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 626 | 245 | 172 | **73** |
| 1 | 371 | 146 | 109 | **37** |
| 2 | 192 | 89 | 69 | **20** |
| 3 | 63 | 31 | 24 | **7** |
| 4 | 40 | 22 | 17 | **5** |
| 5 | 15 | 10 | 9 | **1** |
| 6 | 6 | 5 | 5 | 0 |
| 7 | 4 | 3 | 3 | 0 |
| 8 | 10 | 7 | 7 | 0 |
| 9 | 3 | 3 | 3 | 0 |
| 10 or more | 5 | 4 | 4 | 0 |

| Standard arrivals since the last Premium start | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 425 | 171 | 79 | **92** |
| 1 | 340 | 131 | 93 | **38** |
| 2 | 214 | 86 | 78 | **8** |
| 3 | 109 | 38 | 35 | **3** |
| 4 | 68 | 32 | 30 | **2** |
| 5 | 43 | 26 | 26 | 0 |
| 6 | 50 | 31 | 31 | 0 |
| 7 | 24 | 14 | 14 | 0 |
| 8 | 29 | 18 | 18 | 0 |
| 9 | 9 | 5 | 5 | 0 |
| 10 or more | 24 | 13 | 13 | 0 |

| Standard arrivals since the last Standard start | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 530 | 260 | 219 | **41** |
| 1 | 474 | 157 | 120 | **37** |
| 2 | 200 | 84 | 53 | **31** |
| 3 | 78 | 31 | 17 | **14** |
| 4 | 33 | 19 | 7 | **12** |
| 5 | 14 | 11 | 4 | **7** |
| 6 | 5 | 2 | 1 | **1** |
| 8 | 1 | 1 | 1 | 0 |

| Standard arrivals since the last Premium completion | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 760 | 321 | 208 | **113** |
| 1 | 183 | 80 | 70 | **10** |
| 2 | 118 | 51 | 44 | **7** |
| 3 | 93 | 46 | 39 | **7** |
| 4 | 51 | 18 | 16 | **2** |
| 5 | 45 | 19 | 16 | **3** |
| 6 | 25 | 6 | 6 | 0 |
| 7 | 24 | 7 | 6 | **1** |
| 8 | 9 | 3 | 3 | 0 |
| 9 | 10 | 7 | 7 | 0 |
| 10 or more | 17 | 7 | 7 | 0 |

| Standard arrivals since the last Standard completion | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 1038 | 448 | 348 | **100** |
| 1 | 162 | 68 | 38 | **30** |
| 2 | 91 | 34 | 28 | **6** |
| 3 | 25 | 6 | 4 | **2** |
| 4 | 10 | 5 | 2 | **3** |
| 5 | 7 | 3 | 2 | **1** |
| 6 | 2 | 1 | 0 | **1** |

| Premium starts since the last Premium arrival | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 888 | 375 | 318 | **57** |
| 1 | 296 | 115 | 67 | **48** |
| 2 | 89 | 40 | 16 | **24** |
| 3 | 37 | 19 | 9 | **10** |
| 4 | 18 | 12 | 11 | **1** |
| 5 | 5 | 3 | 1 | **2** |
| 6 | 2 | 1 | 0 | **1** |

| Premium starts since the last Standard arrival | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 910 | 394 | 343 | **51** |
| 1 | 289 | 97 | 53 | **44** |
| 2 | 108 | 52 | 20 | **32** |
| 3 | 27 | 21 | 6 | **15** |
| 4 | 1 | 1 | 0 | **1** |

| Premium starts since the last Standard start | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 765 | 312 | 312 | 0 |
| 1 | 334 | 136 | 85 | **51** |
| 2 | 156 | 72 | 22 | **50** |
| 3 | 53 | 28 | 3 | **25** |
| 4 | 18 | 11 | 0 | **11** |
| 5 | 6 | 4 | 0 | **4** |
| 6 | 2 | 1 | 0 | **1** |
| 7 | 1 | 1 | 0 | **1** |

| Premium starts since the last Premium completion | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 964 | 432 | 346 | **86** |
| 1 | 309 | 111 | 65 | **46** |
| 2 | 62 | 22 | 11 | **11** |

| Premium starts since the last Standard completion | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 952 | 399 | 342 | **57** |
| 1 | 263 | 116 | 62 | **54** |
| 2 | 65 | 25 | 8 | **17** |
| 3 | 39 | 16 | 6 | **10** |
| 4 | 11 | 6 | 4 | **2** |
| 5 | 5 | 3 | 0 | **3** |

| Standard starts since the last Premium arrival | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 790 | 280 | 175 | **105** |
| 1 | 289 | 128 | 109 | **19** |
| 2 | 126 | 71 | 60 | **11** |
| 3 | 57 | 35 | 32 | **3** |
| 4 | 28 | 21 | 20 | **1** |
| 5 | 16 | 12 | 10 | **2** |
| 6 | 14 | 10 | 8 | **2** |
| 7 | 9 | 4 | 4 | 0 |
| 8 | 4 | 3 | 3 | 0 |
| 9 | 2 | 1 | 1 | 0 |

| Standard starts since the last Standard arrival | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 805 | 305 | 203 | **102** |
| 1 | 327 | 146 | 122 | **24** |
| 2 | 135 | 64 | 51 | **13** |
| 3 | 38 | 26 | 25 | **1** |
| 4 | 18 | 15 | 14 | **1** |
| 5 | 10 | 7 | 5 | **2** |
| 6 | 2 | 2 | 2 | 0 |

| Standard starts since the last Premium start | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 570 | 253 | 110 | **143** |
| 1 | 322 | 85 | 85 | 0 |
| 2 | 137 | 58 | 58 | 0 |
| 3 | 93 | 42 | 42 | 0 |
| 4 | 57 | 31 | 31 | 0 |
| 5 | 44 | 24 | 24 | 0 |
| 6 | 29 | 18 | 18 | 0 |
| 7 | 20 | 14 | 14 | 0 |
| 8 | 17 | 9 | 9 | 0 |
| 9 | 12 | 8 | 8 | 0 |
| 10 or more | 34 | 23 | 23 | 0 |

| Standard starts since the last Premium completion | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 647 | 267 | 151 | **116** |
| 1 | 269 | 100 | 88 | **12** |
| 2 | 115 | 54 | 51 | **3** |
| 3 | 107 | 42 | 37 | **5** |
| 4 | 56 | 25 | 25 | 0 |
| 5 | 34 | 20 | 17 | **3** |
| 6 | 38 | 15 | 15 | 0 |
| 7 | 18 | 12 | 10 | **2** |
| 8 | 13 | 9 | 8 | **1** |
| 9 | 12 | 6 | 6 | 0 |
| 10 or more | 26 | 15 | 14 | **1** |

| Standard starts since the last Standard completion | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 1024 | 457 | 329 | **128** |
| 1 | 275 | 93 | 78 | **15** |
| 2 | 36 | 15 | 15 | 0 |

| Premium completions since the last Premium arrival | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 567 | 225 | 194 | **31** |
| 1 | 483 | 213 | 139 | **74** |
| 2 | 181 | 79 | 57 | **22** |
| 3 | 59 | 23 | 15 | **8** |
| 4 | 23 | 11 | 5 | **6** |
| 5 | 10 | 6 | 5 | **1** |
| 6 | 11 | 8 | 7 | **1** |
| 7 | 1 | 0 | 0 | 0 |

| Premium completions since the last Standard arrival | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 575 | 244 | 214 | **30** |
| 1 | 519 | 209 | 138 | **71** |
| 2 | 182 | 73 | 47 | **26** |
| 3 | 48 | 32 | 18 | **14** |
| 4 | 11 | 7 | 5 | **2** |

| Premium completions since the last Premium start | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 371 | 133 | 76 | **57** |
| 1 | 650 | 287 | 201 | **86** |
| 2 | 290 | 137 | 137 | 0 |
| 3 | 24 | 8 | 8 | 0 |

| Premium completions since the last Standard start | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 688 | 298 | 271 | **27** |
| 1 | 463 | 176 | 122 | **54** |
| 2 | 133 | 58 | 24 | **34** |
| 3 | 38 | 25 | 5 | **20** |
| 4 | 8 | 5 | 0 | **5** |
| 5 | 4 | 2 | 0 | **2** |
| 6 | 1 | 1 | 0 | **1** |

| Premium completions since the last Standard completion | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 805 | 349 | 292 | **57** |
| 1 | 306 | 126 | 77 | **49** |
| 2 | 142 | 49 | 34 | **15** |
| 3 | 47 | 25 | 8 | **17** |
| 4 | 23 | 9 | 6 | **3** |
| 5 | 9 | 5 | 3 | **2** |
| 6 | 3 | 2 | 2 | 0 |

| Standard completions since the last Premium arrival | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 320 | 122 | 71 | **51** |
| 1 | 588 | 206 | 160 | **46** |
| 2 | 218 | 106 | 83 | **23** |
| 3 | 91 | 58 | 48 | **10** |
| 4 | 56 | 35 | 31 | **4** |
| 5 | 29 | 16 | 11 | **5** |
| 6 | 15 | 11 | 8 | **3** |
| 7 | 10 | 5 | 4 | **1** |
| 8 | 6 | 4 | 4 | 0 |
| 9 | 1 | 1 | 1 | 0 |
| 10 or more | 1 | 1 | 1 | 0 |

| Standard completions since the last Standard arrival | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 297 | 117 | 74 | **43** |
| 1 | 637 | 249 | 199 | **50** |
| 2 | 240 | 106 | 81 | **25** |
| 3 | 93 | 46 | 34 | **12** |
| 4 | 44 | 27 | 18 | **9** |
| 5 | 18 | 15 | 12 | **3** |
| 6 | 5 | 4 | 4 | 0 |
| 7 | 1 | 1 | 0 | **1** |

| Standard completions since the last Premium start | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 383 | 166 | 80 | **86** |
| 1 | 516 | 178 | 121 | **57** |
| 2 | 178 | 70 | 70 | 0 |
| 3 | 85 | 43 | 43 | 0 |
| 4 | 49 | 28 | 28 | 0 |
| 5 | 32 | 19 | 19 | 0 |
| 6 | 23 | 17 | 17 | 0 |
| 7 | 18 | 11 | 11 | 0 |
| 8 | 15 | 8 | 8 | 0 |
| 9 | 9 | 7 | 7 | 0 |
| 10 or more | 27 | 18 | 18 | 0 |

| Standard completions since the last Standard start | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 311 | 108 | 93 | **15** |
| 1 | 760 | 335 | 287 | **48** |
| 2 | 219 | 100 | 38 | **62** |
| 3 | 45 | 22 | 4 | **18** |

| Standard completions since the last Premium completion | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 530 | 216 | 130 | **86** |
| 1 | 305 | 118 | 91 | **27** |
| 2 | 163 | 70 | 59 | **11** |
| 3 | 97 | 44 | 37 | **7** |
| 4 | 73 | 33 | 29 | **4** |
| 5 | 50 | 22 | 21 | **1** |
| 6 | 34 | 14 | 12 | **2** |
| 7 | 21 | 11 | 10 | **1** |
| 8 | 18 | 12 | 11 | **1** |
| 9 | 15 | 9 | 7 | **2** |
| 10 or more | 29 | 16 | 15 | **1** |

**C2 by two quantities.** Of all pairs of these quantities, longest Standard wait (min) and Premium starts since the last Standard start together predict the real choices best (97.6% on days not used to fit the cells). Each cell: real Standard / decisions, and model Standard if different.

| longest Standard wait (min) \ Premium starts since the last Standard start | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|---|---|---|
| 0.0–0.5 | 0/30 | 0/16 | 0/9 | 0/5 | 0/1 | 0/1 |  |  |
| 0.5–1.0 | 0/48 | 0/25 | 0/12 | 0/1 | 0/1 | 0/1 | 0/1 |  |
| 1.0–1.5 | 0/46 | 0/17 | 0/13 | 0/7 | 0/2 | 1/1 (model **0**) |  |  |
| 1.5–2.0 | 0/37 | 0/25 | 0/9 | 0/4 | 0/3 | 1/1 (model **0**) |  |  |
| 2.0–2.5 | 0/44 | 0/19 | 0/13 | 0/5 | 2/2 (model **0**) | 1/1 (model **0**) | 1/1 (model **0**) | 1/1 (model **0**) |
| 2.5–3.0 | 0/49 | 0/23 | 0/13 | 1/4 (model **0**) | 3/3 (model **0**) |  |  |  |
| 3.0–3.5 | 0/46 | 0/37 | 2/17 (model **0**) | 6/6 (model **0**) | 4/4 (model **0**) |  |  |  |
| 3.5–4.0 | 0/43 | 0/26 | 17/17 (model **0**) | 5/5 (model **0**) | 2/2 (model **0**) | 1/1 (model **0**) |  |  |
| 4.0–4.5 | 0/57 | 17/27 (model **0**) | 16/16 (model **0**) | 7/7 (model **0**) |  |  |  |  |
| 4.5–5.0 | 0/53 | 34/34 (model **0**) | 15/15 (model **0**) | 6/6 (model **0**) |  |  |  |  |
| 5.0–5.5 | 60/60 | 34/34 | 12/12 | 2/2 |  |  |  |  |
| 5.5–6.0 | 80/80 | 23/23 | 5/5 |  |  |  |  |  |
| 6.0–6.5 | 36/36 | 20/20 | 2/2 | 1/1 |  |  |  |  |
| 6.5–7.0 | 42/42 | 6/6 | 3/3 |  |  |  |  |  |
| 7.0–7.5 | 37/37 | 2/2 |  |  |  |  |  |  |
| 7.5–8.0 | 17/17 |  |  |  |  |  |  |  |
| 8.0–8.5 | 17/17 |  |  |  |  |  |  |  |
| 8.5–9.0 | 15/15 |  |  |  |  |  |  |  |
| 9.0–9.5 | 3/3 |  |  |  |  |  |  |  |
| 9.5–10.0 | 2/2 |  |  |  |  |  |  |  |
| 10.0–10.5 | 3/3 |  |  |  |  |  |  |  |

**Example mismatches** (time in minutes from the period start; ids as in events.csv; waits in minutes at that instant)

| Component | Day | Period | Time | Premium waiting (longest wait) | Standard waiting (longest wait) | What differed |
|---|---|---|---|---|---|---|
| C2 type choice | 1 | 2 | 3.082 | 1 (1.99) | 4 (3.75) | real: agent 1 starts Standard customer -2; model: agent 1 starts Premium customer 2 |
| C2 type choice | 1 | 3 | 26.655 | 1 (2.81) | 4 (4.44) | real: agent 1 starts Standard customer 19; model: agent 1 starts Premium customer 22 |
| C2 type choice | 1 | 4 | 16.435 | 2 (6.21) | 4 (2.49) | real: agent 2 starts Standard customer 13; model: agent 2 starts Premium customer 11 |
| C2 type choice | 1 | 4 | 18.810 | 2 (7.10) | 6 (4.77) | real: agent 2 starts Standard customer 14; model: agent 2 starts Premium customer 12 |
| C2 type choice | 1 | 5 | 3.783 | 5 (7.51) | 4 (4.29) | real: agent 1 starts Standard customer -9; model: agent 1 starts Premium customer -3 |
| C2 type choice | 1 | 5 | 19.980 | 1 (3.31) | 4 (3.84) | real: agent 1 starts Standard customer 10; model: agent 1 starts Premium customer 11 |

### Part 2. Input models: subtrace-conditional

Test: univariate W1. Data: days 1–15, 240 periods. Runs per period and configuration: 50. p-values: calibrated null from 20 refits of fit.py; Holm-adjusted across the tested configurations for each output. Full replay (all inputs historical) is not tested.

W measures how far the PIT values are from uniform. Compare it with "95% if correct", the value W stays below 95% of the time when the model is right.

| Configuration | Output | W | 95% if correct | p-value (Holm) | Mean PIT |
|---|---|---|---|---|---|
| all simulated | y1 | 0.037 | 0.050 | 0.296 | 0.54 |
| all simulated | y2 | 0.010 | 0.050 | 1.000 | 0.49 |
| Premium arrivals sim, Standard arrivals sim, service hist | y1 | 0.051 | 0.037 | 0.042 | 0.55 |
| Premium arrivals sim, Standard arrivals sim, service hist | y2 | 0.020 | 0.041 | 1.000 | 0.48 |
| Premium arrivals sim, Standard arrivals hist, service sim | y1 | 0.053 | 0.038 | 0.050 | 0.55 |
| Premium arrivals sim, Standard arrivals hist, service sim | y2 | 0.012 | 0.040 | 1.000 | 0.49 |
| Premium arrivals sim, Standard arrivals hist, service hist | y1 | 0.050 | 0.040 | 0.042 | 0.55 |
| Premium arrivals sim, Standard arrivals hist, service hist | y2 | 0.021 | 0.044 | 1.000 | 0.48 |
| Premium arrivals hist, Standard arrivals sim, service sim | y1 | 0.041 | 0.040 | 0.176 | 0.54 |
| Premium arrivals hist, Standard arrivals sim, service sim | y2 | 0.027 | 0.048 | 1.000 | 0.47 |
| Premium arrivals hist, Standard arrivals sim, service hist | y1 | 0.032 | 0.042 | 0.296 | 0.53 |
| Premium arrivals hist, Standard arrivals sim, service hist | y2 | 0.033 | 0.045 | 1.000 | 0.47 |
| Premium arrivals hist, Standard arrivals hist, service sim | y1 | 0.034 | 0.037 | 0.276 | 0.53 |
| Premium arrivals hist, Standard arrivals hist, service sim | y2 | 0.048 | 0.041 | 0.105 | 0.45 |

Mean PIT: about 0.5 if the model is right; above 0.5, the model underpredicts that output; below 0.5, it overpredicts.

**Importance scores** (shares, sum to 1; read with the W values):

| Output | Premium arrivals | Standard arrivals | Service | Logic |
|---|---|---|---|---|
| y1 | 0.03 | 0.04 | 0.09 | 0.83 |
| y2 | 0.26 | 0.16 | 0.05 | 0.53 |
