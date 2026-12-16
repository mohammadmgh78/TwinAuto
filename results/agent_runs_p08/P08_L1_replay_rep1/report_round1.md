## Validation results (round1)

Data: days 1–15.

### Part 1. Logic: step replay

Every instant with a real event was replayed: the simulator was started in the recorded state just before it, with the recorded inputs, and run to the next recorded event. Steps: 10504; steps with a mismatch: 356.

| Component | Decisions checked | Mismatches |
|---|---|---|
| C1 start or idle | 8098 | 0 |
| C2 type choice | 1050 | **356** |
| C3 order within Premium | 1982 | 0 |
| C4 order within Standard | 2878 | 0 |
| C5 which agent | 4860 | 0 |
| C6 hang-up | 397 | 0 |
| timing | 10504 (steps checked) | 0 |
| state bookkeeping | 10504 (steps checked) | 0 |

C2 is a decision only when both types are waiting. C3 and C4 count the starts of each type. Timing and bookkeeping are checked only in steps where every decision matched.

**C2 type choice: how often a Standard customer was taken when both types were waiting**, by each quantity of the queue and by generic quantities of the day so far (time since the last event of each kind; number of events of one kind since the last of another)

| Premium waiting | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 1 | 577 | 163 | 3 | **160** |
| 2 | 257 | 95 | 0 | **95** |
| 3 | 90 | 39 | 1 | **38** |
| 4 | 80 | 43 | 1 | **42** |
| 5 | 28 | 14 | 1 | **13** |
| 6 | 13 | 6 | 0 | **6** |
| 7 | 5 | 2 | 0 | **2** |

| Standard waiting | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 1 | 476 | 87 | 1 | **86** |
| 2 | 316 | 130 | 1 | **129** |
| 3 | 163 | 83 | 1 | **82** |
| 4 | 64 | 41 | 2 | **39** |
| 5 | 21 | 14 | 1 | **13** |
| 6 | 9 | 6 | 0 | **6** |
| 7 | 1 | 1 | 0 | **1** |

| longest Premium wait (min) | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0.0–0.5 | 166 | 35 | 1 | **34** |
| 0.5–1.0 | 156 | 26 | 1 | **25** |
| 1.0–1.5 | 167 | 52 | 1 | **51** |
| 1.5–2.0 | 105 | 31 | 0 | **31** |
| 2.0–2.5 | 95 | 35 | 1 | **34** |
| 2.5–3.0 | 66 | 26 | 0 | **26** |
| 3.0–3.5 | 58 | 34 | 0 | **34** |
| 3.5–4.0 | 45 | 24 | 1 | **23** |
| 4.0–4.5 | 36 | 18 | 0 | **18** |
| 4.5–5.0 | 33 | 23 | 0 | **23** |
| 5.0–5.5 | 22 | 8 | 1 | **7** |
| 5.5–6.0 | 20 | 12 | 0 | **12** |
| 6.0–6.5 | 20 | 11 | 0 | **11** |
| 6.5–7.0 | 16 | 6 | 0 | **6** |
| 7.0–7.5 | 13 | 7 | 0 | **7** |
| 7.5–8.0 | 11 | 5 | 0 | **5** |
| 8.0–8.5 | 13 | 6 | 0 | **6** |
| 8.5–9.0 | 4 | 2 | 0 | **2** |
| 9.0–9.5 | 1 | 0 | 0 | 0 |
| 10.0–10.5 | 2 | 1 | 0 | **1** |
| 11.0–11.5 | 1 | 0 | 0 | 0 |

| longest Standard wait (min) | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0.0–0.5 | 115 | 0 | 0 | 0 |
| 0.5–1.0 | 137 | 0 | 0 | 0 |
| 1.0–1.5 | 183 | 0 | 0 | 0 |
| 1.5–2.0 | 155 | 0 | 0 | 0 |
| 2.0–2.5 | 148 | 119 | 0 | **119** |
| 2.5–3.0 | 133 | 106 | 0 | **106** |
| 3.0–3.5 | 78 | 60 | 0 | **60** |
| 3.5–4.0 | 50 | 34 | 0 | **34** |
| 4.0–4.5 | 34 | 27 | 0 | **27** |
| 4.5–5.0 | 11 | 10 | 0 | **10** |
| 5.0–5.5 | 5 | 5 | 5 | 0 |
| 6.0–6.5 | 1 | 1 | 1 | 0 |

| time since the last Premium arrival (min) | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0.0–0.5 | 318 | 99 | 2 | **97** |
| 0.5–1.0 | 224 | 58 | 2 | **56** |
| 1.0–1.5 | 177 | 57 | 1 | **56** |
| 1.5–2.0 | 127 | 46 | 0 | **46** |
| 2.0–2.5 | 76 | 33 | 1 | **32** |
| 2.5–3.0 | 36 | 18 | 0 | **18** |
| 3.0–3.5 | 32 | 19 | 0 | **19** |
| 3.5–4.0 | 21 | 11 | 0 | **11** |
| 4.0–4.5 | 15 | 10 | 0 | **10** |
| 4.5–5.0 | 11 | 4 | 0 | **4** |
| 5.0–5.5 | 6 | 3 | 0 | **3** |
| 5.5–6.0 | 4 | 3 | 0 | **3** |
| 6.0–6.5 | 2 | 1 | 0 | **1** |
| 6.5–7.0 | 1 | 0 | 0 | 0 |

| time since the last Standard arrival (min) | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0.0–0.5 | 328 | 88 | 1 | **87** |
| 0.5–1.0 | 255 | 66 | 3 | **63** |
| 1.0–1.5 | 186 | 45 | 0 | **45** |
| 1.5–2.0 | 126 | 45 | 0 | **45** |
| 2.0–2.5 | 67 | 53 | 1 | **52** |
| 2.5–3.0 | 47 | 36 | 0 | **36** |
| 3.0–3.5 | 23 | 17 | 0 | **17** |
| 3.5–4.0 | 12 | 7 | 0 | **7** |
| 4.0–4.5 | 2 | 1 | 0 | **1** |
| 4.5–5.0 | 4 | 4 | 1 | **3** |

| time since the last Premium start (min) | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0.0–0.5 | 112 | 15 | 0 | **15** |
| 0.5–1.0 | 140 | 33 | 2 | **31** |
| 1.0–1.5 | 115 | 39 | 1 | **38** |
| 1.5–2.0 | 124 | 46 | 0 | **46** |
| 2.0–2.5 | 124 | 41 | 2 | **39** |
| 2.5–3.0 | 92 | 41 | 0 | **41** |
| 3.0–3.5 | 69 | 32 | 0 | **32** |
| 3.5–4.0 | 50 | 22 | 1 | **21** |
| 4.0–4.5 | 53 | 22 | 0 | **22** |
| 4.5–5.0 | 31 | 14 | 0 | **14** |
| 5.0–5.5 | 28 | 9 | 0 | **9** |
| 5.5–6.0 | 20 | 12 | 0 | **12** |
| 6.0–6.5 | 17 | 9 | 0 | **9** |
| 6.5–7.0 | 13 | 5 | 0 | **5** |
| 7.0–7.5 | 9 | 6 | 0 | **6** |
| 7.5–8.0 | 6 | 1 | 0 | **1** |
| 8.0–8.5 | 12 | 4 | 0 | **4** |
| 8.5–9.0 | 8 | 3 | 0 | **3** |
| 9.0–9.5 | 5 | 2 | 0 | **2** |
| 9.5–10.0 | 2 | 0 | 0 | 0 |
| 10 or more | 20 | 6 | 0 | **6** |

| time since the last Standard start (min) | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0.0–0.5 | 102 | 41 | 0 | **41** |
| 0.5–1.0 | 135 | 54 | 0 | **54** |
| 1.0–1.5 | 181 | 64 | 1 | **63** |
| 1.5–2.0 | 151 | 55 | 2 | **53** |
| 2.0–2.5 | 135 | 47 | 0 | **47** |
| 2.5–3.0 | 98 | 29 | 0 | **29** |
| 3.0–3.5 | 71 | 14 | 0 | **14** |
| 3.5–4.0 | 56 | 15 | 2 | **13** |
| 4.0–4.5 | 31 | 9 | 0 | **9** |
| 4.5–5.0 | 31 | 11 | 0 | **11** |
| 5.0–5.5 | 18 | 8 | 0 | **8** |
| 5.5–6.0 | 12 | 5 | 0 | **5** |
| 6.0–6.5 | 7 | 2 | 0 | **2** |
| 6.5–7.0 | 3 | 1 | 0 | **1** |
| 7.0–7.5 | 6 | 3 | 1 | **2** |
| 7.5–8.0 | 4 | 3 | 0 | **3** |
| 8.0–8.5 | 1 | 0 | 0 | 0 |
| 8.5–9.0 | 3 | 0 | 0 | 0 |
| 9.0–9.5 | 2 | 0 | 0 | 0 |
| 10 or more | 3 | 1 | 0 | **1** |

| time since the last Premium completion (min) | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0.0–0.5 | 526 | 188 | 4 | **184** |
| 0.5–1.0 | 73 | 23 | 0 | **23** |
| 1.0–1.5 | 66 | 21 | 0 | **21** |
| 1.5–2.0 | 57 | 21 | 1 | **20** |
| 2.0–2.5 | 67 | 24 | 0 | **24** |
| 2.5–3.0 | 49 | 19 | 0 | **19** |
| 3.0–3.5 | 33 | 11 | 0 | **11** |
| 3.5–4.0 | 22 | 11 | 0 | **11** |
| 4.0–4.5 | 30 | 9 | 1 | **8** |
| 4.5–5.0 | 21 | 7 | 0 | **7** |
| 5.0–5.5 | 17 | 4 | 0 | **4** |
| 5.5–6.0 | 10 | 1 | 0 | **1** |
| 6.0–6.5 | 17 | 6 | 0 | **6** |
| 6.5–7.0 | 7 | 3 | 0 | **3** |
| 7.0–7.5 | 9 | 1 | 0 | **1** |
| 7.5–8.0 | 5 | 3 | 0 | **3** |
| 8.0–8.5 | 7 | 2 | 0 | **2** |
| 8.5–9.0 | 2 | 1 | 0 | **1** |
| 9.0–9.5 | 12 | 1 | 0 | **1** |
| 9.5–10.0 | 2 | 0 | 0 | 0 |
| 10 or more | 18 | 6 | 0 | **6** |

| time since the last Standard completion (min) | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0.0–0.5 | 634 | 203 | 2 | **201** |
| 0.5–1.0 | 57 | 17 | 0 | **17** |
| 1.0–1.5 | 69 | 24 | 0 | **24** |
| 1.5–2.0 | 73 | 33 | 1 | **32** |
| 2.0–2.5 | 43 | 11 | 1 | **10** |
| 2.5–3.0 | 51 | 24 | 0 | **24** |
| 3.0–3.5 | 43 | 17 | 1 | **16** |
| 3.5–4.0 | 24 | 10 | 0 | **10** |
| 4.0–4.5 | 13 | 6 | 0 | **6** |
| 4.5–5.0 | 14 | 3 | 1 | **2** |
| 5.0–5.5 | 8 | 4 | 0 | **4** |
| 5.5–6.0 | 5 | 3 | 0 | **3** |
| 6.0–6.5 | 3 | 2 | 0 | **2** |
| 6.5–7.0 | 6 | 3 | 0 | **3** |
| 7.0–7.5 | 2 | 0 | 0 | 0 |
| 7.5–8.0 | 1 | 0 | 0 | 0 |
| 8.0–8.5 | 2 | 2 | 0 | **2** |
| 9.5–10.0 | 1 | 0 | 0 | 0 |
| 10 or more | 1 | 0 | 0 | 0 |

| time since the last Premium hang-up (min) | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| none today | 395 | 120 | 3 | **117** |
| 0.0–0.5 | 20 | 14 | 0 | **14** |
| 0.5–1.0 | 10 | 5 | 0 | **5** |
| 1.0–1.5 | 13 | 5 | 1 | **4** |
| 1.5–2.0 | 18 | 8 | 0 | **8** |
| 2.0–2.5 | 11 | 2 | 0 | **2** |
| 2.5–3.0 | 11 | 5 | 0 | **5** |
| 3.0–3.5 | 7 | 2 | 0 | **2** |
| 3.5–4.0 | 7 | 4 | 0 | **4** |
| 4.0–4.5 | 10 | 4 | 0 | **4** |
| 4.5–5.0 | 8 | 2 | 0 | **2** |
| 5.0–5.5 | 8 | 2 | 0 | **2** |
| 5.5–6.0 | 5 | 2 | 0 | **2** |
| 6.0–6.5 | 1 | 0 | 0 | 0 |
| 6.5–7.0 | 6 | 4 | 0 | **4** |
| 7.0–7.5 | 6 | 3 | 0 | **3** |
| 7.5–8.0 | 8 | 4 | 0 | **4** |
| 8.0–8.5 | 5 | 2 | 0 | **2** |
| 8.5–9.0 | 5 | 3 | 0 | **3** |
| 9.0–9.5 | 5 | 2 | 0 | **2** |
| 9.5–10.0 | 5 | 0 | 0 | 0 |
| 10 or more | 486 | 169 | 2 | **167** |

| time since the last Standard hang-up (min) | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| none today | 46 | 0 | 0 | 0 |
| 0.0–0.5 | 88 | 49 | 3 | **46** |
| 0.5–1.0 | 79 | 49 | 2 | **47** |
| 1.0–1.5 | 61 | 34 | 0 | **34** |
| 1.5–2.0 | 48 | 28 | 0 | **28** |
| 2.0–2.5 | 42 | 20 | 0 | **20** |
| 2.5–3.0 | 52 | 23 | 0 | **23** |
| 3.0–3.5 | 31 | 14 | 0 | **14** |
| 3.5–4.0 | 34 | 20 | 0 | **20** |
| 4.0–4.5 | 43 | 15 | 0 | **15** |
| 4.5–5.0 | 34 | 15 | 0 | **15** |
| 5.0–5.5 | 30 | 16 | 0 | **16** |
| 5.5–6.0 | 21 | 11 | 0 | **11** |
| 6.0–6.5 | 23 | 6 | 0 | **6** |
| 6.5–7.0 | 24 | 15 | 0 | **15** |
| 7.0–7.5 | 15 | 3 | 0 | **3** |
| 7.5–8.0 | 30 | 11 | 0 | **11** |
| 8.0–8.5 | 20 | 10 | 0 | **10** |
| 8.5–9.0 | 14 | 5 | 0 | **5** |
| 9.0–9.5 | 20 | 8 | 0 | **8** |
| 9.5–10.0 | 17 | 9 | 0 | **9** |
| 10 or more | 278 | 1 | 1 | 0 |

| Premium arrivals since the last Standard arrival | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 560 | 180 | 2 | **178** |
| 1 | 343 | 116 | 2 | **114** |
| 2 | 103 | 43 | 1 | **42** |
| 3 | 32 | 19 | 0 | **19** |
| 4 | 9 | 2 | 0 | **2** |
| 5 | 1 | 1 | 0 | **1** |
| 6 | 1 | 0 | 0 | 0 |
| 7 | 1 | 1 | 1 | 0 |

| Premium arrivals since the last Premium start | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 268 | 86 | 0 | **86** |
| 1 | 534 | 167 | 5 | **162** |
| 2 | 162 | 66 | 1 | **65** |
| 3 | 52 | 27 | 0 | **27** |
| 4 | 22 | 12 | 0 | **12** |
| 5 | 9 | 2 | 0 | **2** |
| 6 | 3 | 2 | 0 | **2** |

| Premium arrivals since the last Standard start | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 244 | 133 | 1 | **132** |
| 1 | 362 | 117 | 2 | **115** |
| 2 | 208 | 48 | 0 | **48** |
| 3 | 115 | 29 | 1 | **28** |
| 4 | 60 | 17 | 1 | **16** |
| 5 | 37 | 10 | 0 | **10** |
| 6 | 13 | 4 | 0 | **4** |
| 7 | 7 | 2 | 0 | **2** |
| 8 | 1 | 1 | 1 | 0 |
| 10 or more | 3 | 1 | 0 | **1** |

| Premium arrivals since the last Premium completion | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 593 | 222 | 4 | **218** |
| 1 | 231 | 81 | 2 | **79** |
| 2 | 135 | 32 | 0 | **32** |
| 3 | 63 | 15 | 0 | **15** |
| 4 | 21 | 8 | 0 | **8** |
| 5 | 7 | 4 | 0 | **4** |

| Premium arrivals since the last Standard completion | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 707 | 242 | 2 | **240** |
| 1 | 160 | 52 | 0 | **52** |
| 2 | 81 | 30 | 1 | **29** |
| 3 | 62 | 19 | 0 | **19** |
| 4 | 24 | 13 | 2 | **11** |
| 5 | 11 | 3 | 1 | **2** |
| 6 | 3 | 2 | 0 | **2** |
| 8 | 1 | 1 | 0 | **1** |
| 10 or more | 1 | 0 | 0 | 0 |

| Premium arrivals since the last Premium hang-up | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 54 | 31 | 1 | **30** |
| 1 | 36 | 14 | 0 | **14** |
| 2 | 25 | 6 | 0 | **6** |
| 3 | 27 | 9 | 0 | **9** |
| 4 | 26 | 10 | 0 | **10** |
| 5 | 31 | 15 | 0 | **15** |
| 6 | 23 | 3 | 0 | **3** |
| 7 | 31 | 16 | 0 | **16** |
| 8 | 15 | 8 | 0 | **8** |
| 9 | 12 | 2 | 1 | **1** |
| 10 or more | 770 | 248 | 4 | **244** |

| Premium arrivals since the last Standard hang-up | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 175 | 102 | 3 | **99** |
| 1 | 188 | 101 | 2 | **99** |
| 2 | 113 | 45 | 0 | **45** |
| 3 | 119 | 43 | 0 | **43** |
| 4 | 97 | 34 | 0 | **34** |
| 5 | 44 | 8 | 0 | **8** |
| 6 | 58 | 17 | 0 | **17** |
| 7 | 34 | 7 | 0 | **7** |
| 8 | 29 | 4 | 0 | **4** |
| 9 | 25 | 0 | 0 | 0 |
| 10 or more | 168 | 1 | 1 | 0 |

| Standard arrivals since the last Premium arrival | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 490 | 182 | 4 | **178** |
| 1 | 333 | 73 | 2 | **71** |
| 2 | 135 | 60 | 0 | **60** |
| 3 | 55 | 24 | 0 | **24** |
| 4 | 25 | 12 | 0 | **12** |
| 5 | 6 | 5 | 0 | **5** |
| 6 | 6 | 6 | 0 | **6** |

| Standard arrivals since the last Premium start | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 252 | 85 | 2 | **83** |
| 1 | 283 | 83 | 2 | **81** |
| 2 | 172 | 63 | 1 | **62** |
| 3 | 111 | 30 | 0 | **30** |
| 4 | 92 | 39 | 1 | **38** |
| 5 | 43 | 23 | 0 | **23** |
| 6 | 35 | 10 | 0 | **10** |
| 7 | 26 | 12 | 0 | **12** |
| 8 | 14 | 6 | 0 | **6** |
| 9 | 5 | 3 | 0 | **3** |
| 10 or more | 17 | 8 | 0 | **8** |

| Standard arrivals since the last Standard start | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 250 | 131 | 1 | **130** |
| 1 | 449 | 107 | 3 | **104** |
| 2 | 198 | 58 | 1 | **57** |
| 3 | 98 | 38 | 1 | **37** |
| 4 | 36 | 15 | 0 | **15** |
| 5 | 13 | 9 | 0 | **9** |
| 6 | 5 | 3 | 0 | **3** |
| 7 | 1 | 1 | 0 | **1** |

| Standard arrivals since the last Premium completion | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 604 | 227 | 4 | **223** |
| 1 | 148 | 45 | 1 | **44** |
| 2 | 101 | 35 | 0 | **35** |
| 3 | 53 | 11 | 0 | **11** |
| 4 | 33 | 5 | 1 | **4** |
| 5 | 42 | 13 | 0 | **13** |
| 6 | 25 | 10 | 0 | **10** |
| 7 | 11 | 1 | 0 | **1** |
| 8 | 13 | 5 | 0 | **5** |
| 9 | 4 | 2 | 0 | **2** |
| 10 or more | 16 | 8 | 0 | **8** |

| Standard arrivals since the last Standard completion | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 705 | 243 | 3 | **240** |
| 1 | 158 | 48 | 2 | **46** |
| 2 | 93 | 31 | 1 | **30** |
| 3 | 56 | 19 | 0 | **19** |
| 4 | 24 | 13 | 0 | **13** |
| 5 | 7 | 2 | 0 | **2** |
| 6 | 4 | 4 | 0 | **4** |
| 7 | 3 | 2 | 0 | **2** |

| Standard arrivals since the last Premium hang-up | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 35 | 20 | 0 | **20** |
| 1 | 40 | 14 | 1 | **13** |
| 2 | 28 | 12 | 0 | **12** |
| 3 | 20 | 8 | 0 | **8** |
| 4 | 12 | 4 | 0 | **4** |
| 5 | 17 | 4 | 0 | **4** |
| 6 | 18 | 9 | 0 | **9** |
| 7 | 16 | 5 | 0 | **5** |
| 8 | 9 | 6 | 0 | **6** |
| 9 | 16 | 5 | 0 | **5** |
| 10 or more | 839 | 275 | 5 | **270** |

| Standard arrivals since the last Standard hang-up | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 174 | 115 | 4 | **111** |
| 1 | 152 | 60 | 1 | **59** |
| 2 | 123 | 55 | 0 | **55** |
| 3 | 101 | 39 | 0 | **39** |
| 4 | 85 | 38 | 0 | **38** |
| 5 | 71 | 29 | 0 | **29** |
| 6 | 43 | 12 | 1 | **11** |
| 7 | 41 | 5 | 0 | **5** |
| 8 | 27 | 6 | 0 | **6** |
| 9 | 29 | 2 | 0 | **2** |
| 10 or more | 204 | 1 | 0 | **1** |

| Premium starts since the last Premium arrival | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 782 | 276 | 6 | **270** |
| 1 | 208 | 64 | 0 | **64** |
| 2 | 48 | 18 | 0 | **18** |
| 3 | 11 | 3 | 0 | **3** |
| 4 | 1 | 1 | 0 | **1** |

| Premium starts since the last Standard arrival | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 798 | 277 | 4 | **273** |
| 1 | 204 | 59 | 1 | **58** |
| 2 | 38 | 19 | 0 | **19** |
| 3 | 9 | 6 | 0 | **6** |
| 4 | 1 | 1 | 1 | 0 |

| Premium starts since the last Standard start | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 551 | 227 | 3 | **224** |
| 1 | 247 | 59 | 0 | **59** |
| 2 | 132 | 37 | 1 | **36** |
| 3 | 70 | 23 | 0 | **23** |
| 4 | 31 | 7 | 1 | **6** |
| 5 | 13 | 8 | 1 | **7** |
| 6 | 2 | 0 | 0 | 0 |
| 7 | 2 | 0 | 0 | 0 |
| 8 | 1 | 0 | 0 | 0 |
| 9 | 1 | 1 | 0 | **1** |

| Premium starts since the last Premium completion | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 729 | 274 | 5 | **269** |
| 1 | 264 | 68 | 0 | **68** |
| 2 | 57 | 20 | 1 | **19** |

| Premium starts since the last Standard completion | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 711 | 241 | 2 | **239** |
| 1 | 211 | 79 | 0 | **79** |
| 2 | 87 | 23 | 3 | **20** |
| 3 | 25 | 14 | 1 | **13** |
| 4 | 9 | 3 | 0 | **3** |
| 5 | 2 | 0 | 0 | 0 |
| 6 | 1 | 0 | 0 | 0 |
| 7 | 2 | 1 | 0 | **1** |
| 8 | 2 | 1 | 0 | **1** |

| Premium starts since the last Premium hang-up | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 56 | 32 | 1 | **31** |
| 1 | 34 | 11 | 0 | **11** |
| 2 | 36 | 16 | 0 | **16** |
| 3 | 23 | 8 | 0 | **8** |
| 4 | 21 | 3 | 0 | **3** |
| 5 | 28 | 14 | 0 | **14** |
| 6 | 33 | 11 | 0 | **11** |
| 7 | 21 | 9 | 0 | **9** |
| 8 | 16 | 5 | 0 | **5** |
| 9 | 20 | 4 | 1 | **3** |
| 10 or more | 762 | 249 | 4 | **245** |

| Premium starts since the last Standard hang-up | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 306 | 179 | 5 | **174** |
| 1 | 157 | 75 | 0 | **75** |
| 2 | 112 | 37 | 0 | **37** |
| 3 | 101 | 34 | 0 | **34** |
| 4 | 67 | 16 | 0 | **16** |
| 5 | 62 | 18 | 0 | **18** |
| 6 | 33 | 0 | 0 | 0 |
| 7 | 24 | 2 | 0 | **2** |
| 8 | 20 | 0 | 0 | 0 |
| 9 | 25 | 1 | 1 | 0 |
| 10 or more | 143 | 0 | 0 | 0 |

| Standard starts since the last Premium arrival | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 806 | 229 | 5 | **224** |
| 1 | 148 | 90 | 1 | **89** |
| 2 | 68 | 28 | 0 | **28** |
| 3 | 18 | 9 | 0 | **9** |
| 4 | 7 | 4 | 0 | **4** |
| 5 | 2 | 1 | 0 | **1** |
| 6 | 1 | 1 | 0 | **1** |

| Standard starts since the last Standard arrival | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 800 | 231 | 5 | **226** |
| 1 | 196 | 96 | 1 | **95** |
| 2 | 45 | 26 | 0 | **26** |
| 3 | 7 | 7 | 0 | **7** |
| 4 | 2 | 2 | 0 | **2** |

| Standard starts since the last Premium start | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 499 | 135 | 3 | **132** |
| 1 | 214 | 97 | 3 | **94** |
| 2 | 134 | 54 | 0 | **54** |
| 3 | 84 | 30 | 0 | **30** |
| 4 | 52 | 17 | 0 | **17** |
| 5 | 25 | 12 | 0 | **12** |
| 6 | 20 | 9 | 0 | **9** |
| 7 | 9 | 4 | 0 | **4** |
| 8 | 6 | 1 | 0 | **1** |
| 9 | 3 | 1 | 0 | **1** |
| 10 or more | 4 | 2 | 0 | **2** |

| Standard starts since the last Premium completion | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 586 | 199 | 4 | **195** |
| 1 | 212 | 86 | 2 | **84** |
| 2 | 100 | 31 | 0 | **31** |
| 3 | 63 | 16 | 0 | **16** |
| 4 | 28 | 13 | 0 | **13** |
| 5 | 30 | 6 | 0 | **6** |
| 6 | 14 | 4 | 0 | **4** |
| 7 | 6 | 3 | 0 | **3** |
| 8 | 5 | 1 | 0 | **1** |
| 9 | 2 | 1 | 0 | **1** |
| 10 or more | 4 | 2 | 0 | **2** |

| Standard starts since the last Standard completion | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 778 | 250 | 5 | **245** |
| 1 | 214 | 91 | 1 | **90** |
| 2 | 58 | 21 | 0 | **21** |

| Standard starts since the last Premium hang-up | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 49 | 28 | 1 | **27** |
| 1 | 39 | 16 | 0 | **16** |
| 2 | 35 | 12 | 0 | **12** |
| 3 | 24 | 10 | 0 | **10** |
| 4 | 26 | 10 | 0 | **10** |
| 5 | 18 | 6 | 0 | **6** |
| 6 | 14 | 5 | 0 | **5** |
| 7 | 12 | 5 | 0 | **5** |
| 8 | 17 | 5 | 1 | **4** |
| 9 | 19 | 7 | 0 | **7** |
| 10 or more | 797 | 258 | 4 | **254** |

| Standard starts since the last Standard hang-up | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 237 | 132 | 5 | **127** |
| 1 | 143 | 81 | 0 | **81** |
| 2 | 142 | 60 | 0 | **60** |
| 3 | 103 | 45 | 1 | **44** |
| 4 | 84 | 21 | 0 | **21** |
| 5 | 40 | 13 | 0 | **13** |
| 6 | 48 | 6 | 0 | **6** |
| 7 | 20 | 3 | 0 | **3** |
| 8 | 22 | 1 | 0 | **1** |
| 9 | 15 | 0 | 0 | 0 |
| 10 or more | 196 | 0 | 0 | 0 |

| Premium completions since the last Premium arrival | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 457 | 140 | 2 | **138** |
| 1 | 442 | 153 | 3 | **150** |
| 2 | 120 | 54 | 1 | **53** |
| 3 | 30 | 15 | 0 | **15** |
| 4 | 1 | 0 | 0 | 0 |

| Premium completions since the last Standard arrival | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 446 | 135 | 2 | **133** |
| 1 | 489 | 171 | 2 | **169** |
| 2 | 98 | 42 | 1 | **41** |
| 3 | 17 | 14 | 1 | **13** |

| Premium completions since the last Premium start | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 321 | 88 | 1 | **87** |
| 1 | 445 | 142 | 4 | **138** |
| 2 | 216 | 100 | 1 | **99** |
| 3 | 68 | 32 | 0 | **32** |

| Premium completions since the last Standard start | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 464 | 163 | 2 | **161** |
| 1 | 411 | 144 | 1 | **143** |
| 2 | 115 | 37 | 2 | **35** |
| 3 | 37 | 10 | 0 | **10** |
| 4 | 15 | 7 | 1 | **6** |
| 5 | 4 | 0 | 0 | 0 |
| 6 | 2 | 0 | 0 | 0 |
| 7 | 1 | 0 | 0 | 0 |
| 8 | 1 | 1 | 0 | **1** |

| Premium completions since the last Standard completion | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 581 | 190 | 2 | **188** |
| 1 | 262 | 84 | 0 | **84** |
| 2 | 119 | 49 | 2 | **47** |
| 3 | 54 | 26 | 2 | **24** |
| 4 | 21 | 7 | 0 | **7** |
| 5 | 7 | 3 | 0 | **3** |
| 6 | 2 | 1 | 0 | **1** |
| 7 | 1 | 1 | 0 | **1** |
| 8 | 1 | 0 | 0 | 0 |
| 9 | 1 | 1 | 0 | **1** |
| 10 or more | 1 | 0 | 0 | 0 |

| Premium completions since the last Premium hang-up | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 35 | 19 | 0 | **19** |
| 1 | 45 | 24 | 1 | **23** |
| 2 | 37 | 12 | 0 | **12** |
| 3 | 26 | 11 | 0 | **11** |
| 4 | 24 | 7 | 0 | **7** |
| 5 | 31 | 8 | 0 | **8** |
| 6 | 20 | 5 | 0 | **5** |
| 7 | 21 | 10 | 0 | **10** |
| 8 | 25 | 9 | 0 | **9** |
| 9 | 17 | 7 | 0 | **7** |
| 10 or more | 769 | 250 | 5 | **245** |

| Premium completions since the last Standard hang-up | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 154 | 89 | 2 | **87** |
| 1 | 210 | 106 | 3 | **103** |
| 2 | 162 | 66 | 0 | **66** |
| 3 | 113 | 54 | 0 | **54** |
| 4 | 68 | 20 | 0 | **20** |
| 5 | 63 | 14 | 0 | **14** |
| 6 | 48 | 5 | 0 | **5** |
| 7 | 32 | 5 | 1 | **4** |
| 8 | 36 | 3 | 0 | **3** |
| 9 | 18 | 0 | 0 | 0 |
| 10 or more | 146 | 0 | 0 | 0 |

| Standard completions since the last Premium arrival | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 343 | 120 | 4 | **116** |
| 1 | 506 | 153 | 2 | **151** |
| 2 | 133 | 57 | 0 | **57** |
| 3 | 52 | 26 | 0 | **26** |
| 4 | 13 | 6 | 0 | **6** |
| 5 | 1 | 0 | 0 | 0 |
| 6 | 2 | 0 | 0 | 0 |

| Standard completions since the last Standard arrival | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 345 | 119 | 3 | **116** |
| 1 | 522 | 158 | 2 | **156** |
| 2 | 138 | 58 | 0 | **58** |
| 3 | 38 | 21 | 1 | **20** |
| 4 | 7 | 6 | 0 | **6** |

| Standard completions since the last Premium start | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 339 | 121 | 4 | **117** |
| 1 | 439 | 136 | 1 | **135** |
| 2 | 143 | 54 | 1 | **53** |
| 3 | 58 | 20 | 0 | **20** |
| 4 | 31 | 15 | 0 | **15** |
| 5 | 15 | 8 | 0 | **8** |
| 6 | 12 | 3 | 0 | **3** |
| 7 | 5 | 2 | 0 | **2** |
| 8 | 4 | 1 | 0 | **1** |
| 9 | 2 | 1 | 0 | **1** |
| 10 or more | 2 | 1 | 0 | **1** |

| Standard completions since the last Standard start | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 272 | 112 | 1 | **111** |
| 1 | 506 | 170 | 3 | **167** |
| 2 | 218 | 55 | 1 | **54** |
| 3 | 54 | 25 | 1 | **24** |

| Standard completions since the last Premium completion | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 469 | 172 | 4 | **168** |
| 1 | 254 | 81 | 1 | **80** |
| 2 | 131 | 43 | 0 | **43** |
| 3 | 83 | 26 | 1 | **25** |
| 4 | 50 | 19 | 0 | **19** |
| 5 | 26 | 9 | 0 | **9** |
| 6 | 18 | 5 | 0 | **5** |
| 7 | 10 | 4 | 0 | **4** |
| 8 | 3 | 1 | 0 | **1** |
| 9 | 4 | 1 | 0 | **1** |
| 10 or more | 2 | 1 | 0 | **1** |

| Standard completions since the last Premium hang-up | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 17 | 8 | 1 | **7** |
| 1 | 49 | 26 | 0 | **26** |
| 2 | 32 | 13 | 0 | **13** |
| 3 | 33 | 10 | 0 | **10** |
| 4 | 26 | 12 | 0 | **12** |
| 5 | 19 | 9 | 0 | **9** |
| 6 | 21 | 5 | 0 | **5** |
| 7 | 17 | 8 | 0 | **8** |
| 8 | 16 | 6 | 1 | **5** |
| 9 | 17 | 6 | 0 | **6** |
| 10 or more | 803 | 259 | 4 | **255** |

| Standard completions since the last Standard hang-up | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 117 | 69 | 3 | **66** |
| 1 | 207 | 115 | 2 | **113** |
| 2 | 146 | 72 | 0 | **72** |
| 3 | 111 | 39 | 0 | **39** |
| 4 | 74 | 32 | 0 | **32** |
| 5 | 72 | 21 | 0 | **21** |
| 6 | 43 | 9 | 1 | **8** |
| 7 | 37 | 4 | 0 | **4** |
| 8 | 28 | 0 | 0 | 0 |
| 9 | 15 | 0 | 0 | 0 |
| 10 or more | 200 | 1 | 0 | **1** |

| Premium hang-ups since the last Premium arrival | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 996 | 331 | 5 | **326** |
| 1 | 48 | 26 | 1 | **25** |
| 2 | 6 | 5 | 0 | **5** |

| Premium hang-ups since the last Standard arrival | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 1015 | 342 | 6 | **336** |
| 1 | 33 | 18 | 0 | **18** |
| 2 | 2 | 2 | 0 | **2** |

| Premium hang-ups since the last Premium start | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 994 | 330 | 5 | **325** |
| 1 | 49 | 27 | 1 | **26** |
| 2 | 7 | 5 | 0 | **5** |

| Premium hang-ups since the last Standard start | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 1001 | 334 | 5 | **329** |
| 1 | 48 | 27 | 1 | **26** |
| 2 | 1 | 1 | 0 | **1** |

| Premium hang-ups since the last Premium completion | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 1015 | 343 | 6 | **337** |
| 1 | 35 | 19 | 0 | **19** |

| Premium hang-ups since the last Standard completion | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 1033 | 354 | 5 | **349** |
| 1 | 16 | 7 | 1 | **6** |
| 2 | 1 | 1 | 0 | **1** |

| Premium hang-ups since the last Standard hang-up | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 946 | 321 | 6 | **315** |
| 1 | 79 | 31 | 0 | **31** |
| 2 | 25 | 10 | 0 | **10** |

| Standard hang-ups since the last Premium arrival | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 875 | 260 | 3 | **257** |
| 1 | 134 | 75 | 3 | **72** |
| 2 | 36 | 25 | 0 | **25** |
| 3 | 5 | 2 | 0 | **2** |

| Standard hang-ups since the last Standard arrival | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 876 | 247 | 2 | **245** |
| 1 | 146 | 94 | 4 | **90** |
| 2 | 26 | 19 | 0 | **19** |
| 3 | 2 | 2 | 0 | **2** |

| Standard hang-ups since the last Premium start | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 744 | 183 | 1 | **182** |
| 1 | 208 | 114 | 3 | **111** |
| 2 | 57 | 38 | 1 | **37** |
| 3 | 22 | 16 | 0 | **16** |
| 4 | 10 | 6 | 1 | **5** |
| 5 | 9 | 5 | 0 | **5** |

| Standard hang-ups since the last Standard start | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 813 | 230 | 1 | **229** |
| 1 | 199 | 103 | 3 | **100** |
| 2 | 32 | 25 | 1 | **24** |
| 3 | 6 | 4 | 1 | **3** |

| Standard hang-ups since the last Premium completion | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 896 | 273 | 4 | **269** |
| 1 | 98 | 52 | 0 | **52** |
| 2 | 37 | 27 | 1 | **26** |
| 3 | 11 | 7 | 0 | **7** |
| 4 | 5 | 2 | 1 | **1** |
| 5 | 3 | 1 | 0 | **1** |

| Standard hang-ups since the last Standard completion | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 933 | 293 | 3 | **290** |
| 1 | 93 | 54 | 3 | **51** |
| 2 | 11 | 7 | 0 | **7** |
| 3 | 11 | 6 | 0 | **6** |
| 4 | 2 | 2 | 0 | **2** |

| Standard hang-ups since the last Premium hang-up | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 150 | 41 | 0 | **41** |
| 1 | 134 | 40 | 1 | **39** |
| 2 | 93 | 34 | 0 | **34** |
| 3 | 89 | 36 | 1 | **35** |
| 4 | 104 | 38 | 1 | **37** |
| 5 | 73 | 24 | 1 | **23** |
| 6 | 66 | 14 | 0 | **14** |
| 7 | 51 | 24 | 0 | **24** |
| 8 | 31 | 10 | 0 | **10** |
| 9 | 48 | 22 | 1 | **21** |
| 10 or more | 211 | 79 | 1 | **78** |

**C2 by two quantities.** Of all pairs of these quantities, longest Standard wait (min) and Premium starts since the last Standard hang-up together predict the real choices best (95.4% on days not used to fit the cells). Each cell: real Standard / decisions, and model Standard if different.

| longest Standard wait (min) \ Premium starts since the last Standard hang-up | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 or more |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.0–0.5 | 0/20 | 0/12 | 0/14 | 0/12 | 0/10 | 0/12 | 0/3 | 0/3 | 0/1 | 0/3 | 0/25 |
| 0.5–1.0 | 0/27 | 0/26 | 0/16 | 0/12 | 0/9 | 0/4 | 0/5 | 0/2 | 0/5 | 0/6 | 0/25 |
| 1.0–1.5 | 0/34 | 0/20 | 0/20 | 0/25 | 0/16 | 0/12 | 0/6 | 0/2 | 0/6 | 0/6 | 0/36 |
| 1.5–2.0 | 0/46 | 0/22 | 0/21 | 0/14 | 0/9 | 0/6 | 0/10 | 0/4 | 0/4 | 0/2 | 0/17 |
| 2.0–2.5 | 45/45 (model **0**) | 34/35 (model **0**) | 17/17 (model **0**) | 11/12 (model **0**) | 5/6 (model **0**) | 6/10 (model **0**) | 0/4 | 1/5 (model **0**) |  | 0/3 | 0/11 |
| 2.5–3.0 | 51/51 (model **0**) | 23/23 (model **0**) | 11/12 (model **0**) | 12/14 (model **0**) | 3/5 (model **0**) | 5/6 (model **0**) | 0/2 | 1/4 (model **0**) | 0/1 |  | 0/15 |
| 3.0–3.5 | 28/28 (model **0**) | 12/13 (model **0**) | 5/6 (model **0**) | 7/7 (model **0**) | 4/6 (model **0**) | 4/4 (model **0**) | 0/3 | 0/1 | 0/1 | 0/2 | 0/7 |
| 3.5–4.0 | 22/22 (model **0**) | 3/3 (model **0**) | 3/5 (model **0**) | 2/2 (model **0**) | 2/4 (model **0**) | 2/5 (model **0**) |  | 0/3 |  | 0/1 | 0/5 |
| 4.0–4.5 | 19/19 (model **0**) | 2/2 (model **0**) | 1/1 (model **0**) | 2/3 (model **0**) | 2/2 (model **0**) | 1/3 (model **0**) |  |  | 0/1 | 0/1 | 0/2 |
| 4.5–5.0 | 9/9 (model **0**) | 1/1 (model **0**) |  |  |  |  |  |  | 0/1 |  |  |
| 5.0–5.5 | 4/4 |  |  |  |  |  |  |  |  | 1/1 |  |
| 6.0–6.5 | 1/1 |  |  |  |  |  |  |  |  |  |  |

**Example mismatches** (time in minutes from the period start; ids as in events.csv; waits in minutes at that instant)

| Component | Day | Period | Time | Premium waiting (longest wait) | Standard waiting (longest wait) | What differed |
|---|---|---|---|---|---|---|
| C2 type choice | 1 | 2 | 20.872 | 1 (1.07) | 2 (3.26) | real: agent 3 starts Standard customer 13; model: agent 3 starts Premium customer 15 |
| C2 type choice | 1 | 2 | 26.239 | 2 (0.43) | 1 (2.27) | real: agent 2 starts Standard customer 19; model: agent 2 starts Premium customer 20 |
| C2 type choice | 1 | 3 | 0.652 | 1 (2.08) | 5 (2.75) | real: agent 1 starts Standard customer -2; model: agent 1 starts Premium customer -3 |
| C2 type choice | 1 | 3 | 1.477 | 4 (2.91) | 4 (2.18) | real: agent 2 starts Standard customer -5; model: agent 2 starts Premium customer -3 |
| C2 type choice | 1 | 3 | 2.893 | 4 (1.94) | 3 (2.96) | real: agent 1 starts Standard customer -6; model: agent 1 starts Premium customer 1 |
| C2 type choice | 1 | 3 | 4.520 | 6 (3.57) | 3 (4.24) | real: agent 3 starts Standard customer 0; model: agent 3 starts Premium customer 1 |

### Part 2. Input models: subtrace-conditional

Test: univariate W1. Data: days 1–15, 240 periods. Runs per period and configuration: 50. p-values: calibrated null from 20 refits of fit.py; Holm-adjusted across the tested configurations for each output. Patience is always simulated by the model.

W measures how far the PIT values are from uniform. Compare it with "95% if correct", the value W stays below 95% of the time when the model is right.

| Configuration | Output | W | 95% if correct | p-value (Holm) | Mean PIT |
|---|---|---|---|---|---|
| all simulated | y1 | 0.070 | 0.038 | 0.008 | 0.57 |
| all simulated | y2 | 0.038 | 0.036 | 0.112 | 0.47 |
| all simulated | y3 | 0.032 | 0.040 | 0.654 | 0.47 |
| all simulated | y4 | 0.011 | 0.041 | 1.000 | 0.50 |
| Premium arrivals sim, Standard arrivals sim, service hist | y1 | 0.084 | 0.034 | 0.008 | 0.58 |
| Premium arrivals sim, Standard arrivals sim, service hist | y2 | 0.048 | 0.043 | 0.112 | 0.46 |
| Premium arrivals sim, Standard arrivals sim, service hist | y3 | 0.030 | 0.038 | 0.654 | 0.47 |
| Premium arrivals sim, Standard arrivals sim, service hist | y4 | 0.014 | 0.043 | 1.000 | 0.49 |
| Premium arrivals sim, Standard arrivals hist, service sim | y1 | 0.081 | 0.035 | 0.008 | 0.58 |
| Premium arrivals sim, Standard arrivals hist, service sim | y2 | 0.051 | 0.037 | 0.036 | 0.45 |
| Premium arrivals sim, Standard arrivals hist, service sim | y3 | 0.033 | 0.037 | 0.608 | 0.47 |
| Premium arrivals sim, Standard arrivals hist, service sim | y4 | 0.013 | 0.040 | 1.000 | 0.51 |
| Premium arrivals sim, Standard arrivals hist, service hist | y1 | 0.097 | 0.036 | 0.008 | 0.60 |
| Premium arrivals sim, Standard arrivals hist, service hist | y2 | 0.065 | 0.038 | 0.014 | 0.44 |
| Premium arrivals sim, Standard arrivals hist, service hist | y3 | 0.029 | 0.037 | 0.654 | 0.47 |
| Premium arrivals sim, Standard arrivals hist, service hist | y4 | 0.022 | 0.038 | 1.000 | 0.51 |
| Premium arrivals hist, Standard arrivals sim, service sim | y1 | 0.091 | 0.037 | 0.008 | 0.59 |
| Premium arrivals hist, Standard arrivals sim, service sim | y2 | 0.040 | 0.043 | 0.112 | 0.46 |
| Premium arrivals hist, Standard arrivals sim, service sim | y3 | 0.068 | 0.040 | 0.016 | 0.43 |
| Premium arrivals hist, Standard arrivals sim, service sim | y4 | 0.020 | 0.040 | 1.000 | 0.52 |
| Premium arrivals hist, Standard arrivals sim, service hist | y1 | 0.109 | 0.040 | 0.008 | 0.61 |
| Premium arrivals hist, Standard arrivals sim, service hist | y2 | 0.049 | 0.045 | 0.112 | 0.45 |
| Premium arrivals hist, Standard arrivals sim, service hist | y3 | 0.032 | 0.036 | 0.608 | 0.47 |
| Premium arrivals hist, Standard arrivals sim, service hist | y4 | 0.026 | 0.040 | 1.000 | 0.52 |
| Premium arrivals hist, Standard arrivals hist, service sim | y1 | 0.087 | 0.037 | 0.008 | 0.59 |
| Premium arrivals hist, Standard arrivals hist, service sim | y2 | 0.059 | 0.043 | 0.050 | 0.44 |
| Premium arrivals hist, Standard arrivals hist, service sim | y3 | 0.024 | 0.036 | 0.654 | 0.48 |
| Premium arrivals hist, Standard arrivals hist, service sim | y4 | 0.040 | 0.046 | 0.679 | 0.54 |
| arrivals and service hist | y1 | 0.120 | 0.040 | 0.008 | 0.62 |
| arrivals and service hist | y2 | 0.095 | 0.041 | 0.008 | 0.41 |
| arrivals and service hist | y3 | 0.028 | 0.039 | 0.654 | 0.47 |
| arrivals and service hist | y4 | 0.011 | 0.040 | 1.000 | 0.51 |

Mean PIT: about 0.5 if the model is right; above 0.5, the model underpredicts that output; below 0.5, it overpredicts.

**Importance scores** (shares, sum to 1; read with the W values):

| Output | Premium arrivals | Standard arrivals | Service | Logic |
|---|---|---|---|---|
| y1 | 0.11 | 0.04 | 0.09 | 0.76 |
| y2 | 0.06 | 0.19 | 0.23 | 0.51 |
| y3 | 0.01 | 0.01 | 0.01 | 0.97 |
| y4 | 0.05 | 0.03 | 0.02 | 0.90 |
