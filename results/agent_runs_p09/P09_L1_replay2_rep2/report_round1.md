## Validation results (round1)

Data: days 1–15.

### Part 1. Logic: step replay

Every instant with a real event was replayed: the simulator was started in the recorded state just before it, with the recorded inputs, and run to the next recorded event. Steps: 7759; steps with a mismatch: 133.

| Component | Decisions checked | Mismatches |
|---|---|---|
| C1 start or wait | 4548 | **133** |
| C2 which customer | 3885 | 0 |
| C3 which agent | 3885 | 0 |
| timing | 7759 (steps checked) | 0 |
| state bookkeeping | 7759 (steps checked) | 0 |

C1 is a decision whenever someone is waiting (callers who arrive at that instant included) and an agent is free (agents who finish a call at that instant included). C2 and C3 count the starts. Timing and bookkeeping are checked only in steps where every decision matched.

**C1 start or wait: how often someone started when someone was waiting and an agent was free**, by each quantity of the queue and the agents and by generic quantities of the day so far (time since the last event of each kind; number of events of one kind since the last of another)

| callers waiting | Decisions | Real starts someone | Model starts someone | Mismatches |
|---|---|---|---|---|
| 1 | 2541 | 2207 | 2074 | **133** |
| 2 | 717 | 508 | 508 | 0 |
| 3 | 468 | 348 | 348 | 0 |
| 4 | 262 | 262 | 262 | 0 |
| 5 | 159 | 159 | 159 | 0 |
| 6 | 114 | 114 | 114 | 0 |
| 7 | 68 | 68 | 68 | 0 |
| 8 | 58 | 58 | 58 | 0 |
| 9 | 54 | 54 | 54 | 0 |
| 10 | 42 | 42 | 42 | 0 |
| 11 | 23 | 23 | 23 | 0 |
| 12 | 16 | 16 | 16 | 0 |
| 13 | 12 | 12 | 12 | 0 |
| 14 | 7 | 7 | 7 | 0 |
| 15 | 4 | 4 | 4 | 0 |
| 16 | 3 | 3 | 3 | 0 |

| longest wait (min) | Decisions | Real starts someone | Model starts someone | Mismatches |
|---|---|---|---|---|
| 0.0–0.5 | 2206 | 1787 | 1654 | **133** |
| 0.5–1.0 | 312 | 226 | 226 | 0 |
| 1.0–1.5 | 284 | 235 | 235 | 0 |
| 1.5–2.0 | 257 | 218 | 218 | 0 |
| 2.0–2.5 | 229 | 200 | 200 | 0 |
| 2.5–3.0 | 177 | 156 | 156 | 0 |
| 3.0–3.5 | 164 | 153 | 153 | 0 |
| 3.5–4.0 | 134 | 128 | 128 | 0 |
| 4.0–4.5 | 104 | 102 | 102 | 0 |
| 4.5–5.0 | 93 | 92 | 92 | 0 |
| 5.0–5.5 | 86 | 86 | 86 | 0 |
| 5.5–6.0 | 57 | 57 | 57 | 0 |
| 6.0–6.5 | 52 | 52 | 52 | 0 |
| 6.5–7.0 | 45 | 45 | 45 | 0 |
| 7.0–7.5 | 40 | 40 | 40 | 0 |
| 7.5–8.0 | 43 | 43 | 43 | 0 |
| 8.0–8.5 | 25 | 25 | 25 | 0 |
| 8.5–9.0 | 38 | 38 | 38 | 0 |
| 9.0–9.5 | 28 | 28 | 28 | 0 |
| 9.5–10.0 | 17 | 17 | 17 | 0 |
| 10.0–10.5 | 16 | 16 | 16 | 0 |
| 10.5–11.0 | 27 | 27 | 27 | 0 |
| 11.0–11.5 | 16 | 16 | 16 | 0 |
| 11.5–12.0 | 12 | 12 | 12 | 0 |
| 12.0–12.5 | 15 | 15 | 15 | 0 |
| 12.5–13.0 | 10 | 10 | 10 | 0 |
| 13.0–13.5 | 8 | 8 | 8 | 0 |
| 13.5–14.0 | 13 | 13 | 13 | 0 |
| 14.0–14.5 | 9 | 9 | 9 | 0 |
| 14.5–15.0 | 6 | 6 | 6 | 0 |
| 15.0–15.5 | 1 | 1 | 1 | 0 |
| 15.5–16.0 | 10 | 10 | 10 | 0 |
| 16.0–16.5 | 5 | 5 | 5 | 0 |
| 16.5–17.0 | 2 | 2 | 2 | 0 |
| 17.0–17.5 | 1 | 1 | 1 | 0 |
| 17.5–18.0 | 1 | 1 | 1 | 0 |
| 19.0–19.5 | 2 | 2 | 2 | 0 |
| 19.5–20.0 | 1 | 1 | 1 | 0 |
| 20.0–20.5 | 1 | 1 | 1 | 0 |
| 20.5–21.0 | 1 | 1 | 1 | 0 |

| free agents | Decisions | Real starts someone | Model starts someone | Mismatches |
|---|---|---|---|---|
| 1 | 804 | 804 | 804 | 0 |
| 2 | 834 | 834 | 834 | 0 |
| 1, 2 | 91 | 91 | 91 | 0 |
| 3 | 1174 | 511 | 378 | **133** |
| 1, 3 | 447 | 447 | 447 | 0 |
| 2, 3 | 716 | 716 | 716 | 0 |
| 1, 2, 3 | 482 | 482 | 482 | 0 |

| time since the last arrival (min) | Decisions | Real starts someone | Model starts someone | Mismatches |
|---|---|---|---|---|
| 0.0–0.5 | 3056 | 2393 | 2260 | **133** |
| 0.5–1.0 | 505 | 505 | 505 | 0 |
| 1.0–1.5 | 339 | 339 | 339 | 0 |
| 1.5–2.0 | 238 | 238 | 238 | 0 |
| 2.0–2.5 | 148 | 148 | 148 | 0 |
| 2.5–3.0 | 90 | 90 | 90 | 0 |
| 3.0–3.5 | 74 | 74 | 74 | 0 |
| 3.5–4.0 | 34 | 34 | 34 | 0 |
| 4.0–4.5 | 21 | 21 | 21 | 0 |
| 4.5–5.0 | 16 | 16 | 16 | 0 |
| 5.0–5.5 | 9 | 9 | 9 | 0 |
| 5.5–6.0 | 9 | 9 | 9 | 0 |
| 6.0–6.5 | 4 | 4 | 4 | 0 |
| 6.5–7.0 | 2 | 2 | 2 | 0 |
| 7.0–7.5 | 1 | 1 | 1 | 0 |
| 8.0–8.5 | 1 | 1 | 1 | 0 |
| 8.5–9.0 | 1 | 1 | 1 | 0 |

| time since the last start by agent 1 (min) | Decisions | Real starts someone | Model starts someone | Mismatches |
|---|---|---|---|---|
| none today | 15 | 15 | 15 | 0 |
| 0.0–0.5 | 400 | 311 | 286 | **25** |
| 0.5–1.0 | 478 | 387 | 366 | **21** |
| 1.0–1.5 | 511 | 398 | 380 | **18** |
| 1.5–2.0 | 553 | 457 | 433 | **24** |
| 2.0–2.5 | 549 | 462 | 449 | **13** |
| 2.5–3.0 | 419 | 361 | 350 | **11** |
| 3.0–3.5 | 373 | 331 | 326 | **5** |
| 3.5–4.0 | 293 | 265 | 257 | **8** |
| 4.0–4.5 | 216 | 202 | 199 | **3** |
| 4.5–5.0 | 186 | 166 | 165 | **1** |
| 5.0–5.5 | 127 | 117 | 115 | **2** |
| 5.5–6.0 | 87 | 85 | 85 | 0 |
| 6.0–6.5 | 67 | 65 | 64 | **1** |
| 6.5–7.0 | 59 | 56 | 55 | **1** |
| 7.0–7.5 | 53 | 50 | 50 | 0 |
| 7.5–8.0 | 36 | 35 | 35 | 0 |
| 8.0–8.5 | 27 | 24 | 24 | 0 |
| 8.5–9.0 | 22 | 22 | 22 | 0 |
| 9.0–9.5 | 12 | 12 | 12 | 0 |
| 9.5–10.0 | 10 | 9 | 9 | 0 |
| 10 or more | 55 | 55 | 55 | 0 |

| time since the last start by agent 2 (min) | Decisions | Real starts someone | Model starts someone | Mismatches |
|---|---|---|---|---|
| none today | 38 | 38 | 38 | 0 |
| 0.0–0.5 | 379 | 236 | 203 | **33** |
| 0.5–1.0 | 403 | 288 | 262 | **26** |
| 1.0–1.5 | 485 | 386 | 369 | **17** |
| 1.5–2.0 | 494 | 398 | 384 | **14** |
| 2.0–2.5 | 443 | 383 | 370 | **13** |
| 2.5–3.0 | 387 | 335 | 327 | **8** |
| 3.0–3.5 | 347 | 313 | 304 | **9** |
| 3.5–4.0 | 300 | 273 | 269 | **4** |
| 4.0–4.5 | 205 | 193 | 190 | **3** |
| 4.5–5.0 | 159 | 146 | 146 | 0 |
| 5.0–5.5 | 149 | 145 | 142 | **3** |
| 5.5–6.0 | 104 | 102 | 101 | **1** |
| 6.0–6.5 | 94 | 94 | 94 | 0 |
| 6.5–7.0 | 63 | 62 | 62 | 0 |
| 7.0–7.5 | 79 | 78 | 78 | 0 |
| 7.5–8.0 | 47 | 47 | 47 | 0 |
| 8.0–8.5 | 49 | 49 | 47 | **2** |
| 8.5–9.0 | 36 | 36 | 36 | 0 |
| 9.0–9.5 | 34 | 33 | 33 | 0 |
| 9.5–10.0 | 30 | 28 | 28 | 0 |
| 10 or more | 223 | 222 | 222 | 0 |

| time since the last start by agent 3 (min) | Decisions | Real starts someone | Model starts someone | Mismatches |
|---|---|---|---|---|
| none today | 727 | 496 | 496 | 0 |
| 0.0–0.5 | 132 | 132 | 132 | 0 |
| 0.5–1.0 | 128 | 128 | 128 | 0 |
| 1.0–1.5 | 147 | 147 | 147 | 0 |
| 1.5–2.0 | 146 | 146 | 146 | 0 |
| 2.0–2.5 | 159 | 159 | 157 | **2** |
| 2.5–3.0 | 149 | 149 | 148 | **1** |
| 3.0–3.5 | 147 | 147 | 143 | **4** |
| 3.5–4.0 | 132 | 132 | 132 | 0 |
| 4.0–4.5 | 146 | 146 | 145 | **1** |
| 4.5–5.0 | 157 | 157 | 151 | **6** |
| 5.0–5.5 | 118 | 118 | 111 | **7** |
| 5.5–6.0 | 114 | 114 | 105 | **9** |
| 6.0–6.5 | 97 | 97 | 88 | **9** |
| 6.5–7.0 | 75 | 75 | 71 | **4** |
| 7.0–7.5 | 85 | 85 | 80 | **5** |
| 7.5–8.0 | 64 | 64 | 55 | **9** |
| 8.0–8.5 | 66 | 66 | 60 | **6** |
| 8.5–9.0 | 57 | 57 | 52 | **5** |
| 9.0–9.5 | 48 | 48 | 43 | **5** |
| 9.5–10.0 | 37 | 37 | 31 | **6** |
| 10 or more | 1617 | 1185 | 1131 | **54** |

| time since the last completion by agent 1 (min) | Decisions | Real starts someone | Model starts someone | Mismatches |
|---|---|---|---|---|
| none today | 31 | 26 | 26 | 0 |
| 0.0–0.5 | 1444 | 1374 | 1369 | **5** |
| 0.5–1.0 | 460 | 392 | 377 | **15** |
| 1.0–1.5 | 424 | 351 | 340 | **11** |
| 1.5–2.0 | 403 | 346 | 333 | **13** |
| 2.0–2.5 | 348 | 274 | 258 | **16** |
| 2.5–3.0 | 306 | 239 | 228 | **11** |
| 3.0–3.5 | 237 | 186 | 172 | **14** |
| 3.5–4.0 | 199 | 158 | 150 | **8** |
| 4.0–4.5 | 142 | 111 | 99 | **12** |
| 4.5–5.0 | 121 | 95 | 91 | **4** |
| 5.0–5.5 | 107 | 79 | 71 | **8** |
| 5.5–6.0 | 57 | 43 | 38 | **5** |
| 6.0–6.5 | 36 | 30 | 29 | **1** |
| 6.5–7.0 | 49 | 39 | 37 | **2** |
| 7.0–7.5 | 38 | 32 | 28 | **4** |
| 7.5–8.0 | 22 | 19 | 19 | 0 |
| 8.0–8.5 | 32 | 23 | 21 | **2** |
| 8.5–9.0 | 17 | 11 | 10 | **1** |
| 9.0–9.5 | 16 | 11 | 10 | **1** |
| 9.5–10.0 | 10 | 7 | 7 | 0 |
| 10 or more | 49 | 39 | 39 | 0 |

| time since the last completion by agent 2 (min) | Decisions | Real starts someone | Model starts someone | Mismatches |
|---|---|---|---|---|
| none today | 54 | 45 | 45 | 0 |
| 0.0–0.5 | 1327 | 1256 | 1255 | **1** |
| 0.5–1.0 | 384 | 319 | 313 | **6** |
| 1.0–1.5 | 388 | 328 | 318 | **10** |
| 1.5–2.0 | 329 | 262 | 255 | **7** |
| 2.0–2.5 | 291 | 241 | 232 | **9** |
| 2.5–3.0 | 277 | 227 | 216 | **11** |
| 3.0–3.5 | 227 | 191 | 177 | **14** |
| 3.5–4.0 | 200 | 162 | 149 | **13** |
| 4.0–4.5 | 142 | 116 | 104 | **12** |
| 4.5–5.0 | 143 | 121 | 111 | **10** |
| 5.0–5.5 | 96 | 78 | 73 | **5** |
| 5.5–6.0 | 83 | 64 | 58 | **6** |
| 6.0–6.5 | 62 | 50 | 46 | **4** |
| 6.5–7.0 | 60 | 51 | 50 | **1** |
| 7.0–7.5 | 63 | 54 | 49 | **5** |
| 7.5–8.0 | 52 | 42 | 39 | **3** |
| 8.0–8.5 | 44 | 35 | 32 | **3** |
| 8.5–9.0 | 36 | 30 | 27 | **3** |
| 9.0–9.5 | 35 | 29 | 27 | **2** |
| 9.5–10.0 | 19 | 14 | 13 | **1** |
| 10 or more | 236 | 170 | 163 | **7** |

| time since the last completion by agent 3 (min) | Decisions | Real starts someone | Model starts someone | Mismatches |
|---|---|---|---|---|
| none today | 787 | 556 | 556 | 0 |
| 0.0–0.5 | 478 | 478 | 462 | **16** |
| 0.5–1.0 | 143 | 143 | 125 | **18** |
| 1.0–1.5 | 144 | 144 | 131 | **13** |
| 1.5–2.0 | 134 | 134 | 130 | **4** |
| 2.0–2.5 | 146 | 146 | 136 | **10** |
| 2.5–3.0 | 126 | 126 | 122 | **4** |
| 3.0–3.5 | 117 | 117 | 112 | **5** |
| 3.5–4.0 | 118 | 118 | 112 | **6** |
| 4.0–4.5 | 111 | 111 | 106 | **5** |
| 4.5–5.0 | 111 | 111 | 105 | **6** |
| 5.0–5.5 | 88 | 88 | 84 | **4** |
| 5.5–6.0 | 73 | 73 | 64 | **9** |
| 6.0–6.5 | 64 | 64 | 58 | **6** |
| 6.5–7.0 | 75 | 75 | 66 | **9** |
| 7.0–7.5 | 58 | 58 | 53 | **5** |
| 7.5–8.0 | 42 | 42 | 40 | **2** |
| 8.0–8.5 | 39 | 39 | 37 | **2** |
| 8.5–9.0 | 47 | 47 | 44 | **3** |
| 9.0–9.5 | 37 | 37 | 32 | **5** |
| 9.5–10.0 | 36 | 36 | 35 | **1** |
| 10 or more | 1574 | 1142 | 1142 | 0 |

| arrivals since the last start by agent 1 | Decisions | Real starts someone | Model starts someone | Mismatches |
|---|---|---|---|---|
| 0 | 512 | 512 | 512 | 0 |
| 1 | 1692 | 1497 | 1447 | **50** |
| 2 | 1247 | 980 | 899 | **81** |
| 3 | 588 | 449 | 447 | **2** |
| 4 | 268 | 216 | 216 | 0 |
| 5 | 133 | 125 | 125 | 0 |
| 6 | 44 | 42 | 42 | 0 |
| 7 | 31 | 31 | 31 | 0 |
| 8 | 16 | 16 | 16 | 0 |
| 9 | 10 | 10 | 10 | 0 |
| 10 or more | 7 | 7 | 7 | 0 |

| arrivals since the last start by agent 2 | Decisions | Real starts someone | Model starts someone | Mismatches |
|---|---|---|---|---|
| 0 | 486 | 486 | 486 | 0 |
| 1 | 1525 | 1223 | 1135 | **88** |
| 2 | 1241 | 1029 | 994 | **35** |
| 3 | 700 | 598 | 590 | **8** |
| 4 | 352 | 310 | 308 | **2** |
| 5 | 144 | 140 | 140 | 0 |
| 6 | 62 | 61 | 61 | 0 |
| 7 | 21 | 21 | 21 | 0 |
| 8 | 8 | 8 | 8 | 0 |
| 9 | 5 | 5 | 5 | 0 |
| 10 or more | 4 | 4 | 4 | 0 |

| arrivals since the last start by agent 3 | Decisions | Real starts someone | Model starts someone | Mismatches |
|---|---|---|---|---|
| 0 | 285 | 285 | 285 | 0 |
| 1 | 453 | 453 | 452 | **1** |
| 2 | 468 | 468 | 460 | **8** |
| 3 | 416 | 411 | 390 | **21** |
| 4 | 341 | 335 | 311 | **24** |
| 5 | 286 | 278 | 246 | **32** |
| 6 | 194 | 185 | 166 | **19** |
| 7 | 167 | 152 | 136 | **16** |
| 8 | 125 | 104 | 100 | **4** |
| 9 | 110 | 86 | 83 | **3** |
| 10 or more | 1703 | 1128 | 1123 | **5** |

| arrivals since the last completion by agent 1 | Decisions | Real starts someone | Model starts someone | Mismatches |
|---|---|---|---|---|
| 0 | 1406 | 1406 | 1406 | 0 |
| 1 | 1366 | 1213 | 1201 | **12** |
| 2 | 917 | 764 | 717 | **47** |
| 3 | 455 | 247 | 175 | **72** |
| 4 | 215 | 117 | 115 | **2** |
| 5 | 111 | 68 | 68 | 0 |
| 6 | 38 | 32 | 32 | 0 |
| 7 | 17 | 15 | 15 | 0 |
| 8 | 12 | 12 | 12 | 0 |
| 9 | 7 | 7 | 7 | 0 |
| 10 or more | 4 | 4 | 4 | 0 |

| arrivals since the last completion by agent 2 | Decisions | Real starts someone | Model starts someone | Mismatches |
|---|---|---|---|---|
| 0 | 1316 | 1316 | 1316 | 0 |
| 1 | 1140 | 996 | 990 | **6** |
| 2 | 880 | 740 | 708 | **32** |
| 3 | 571 | 421 | 358 | **63** |
| 4 | 304 | 199 | 177 | **22** |
| 5 | 178 | 115 | 106 | **9** |
| 6 | 88 | 53 | 53 | 0 |
| 7 | 39 | 24 | 23 | **1** |
| 8 | 19 | 12 | 12 | 0 |
| 9 | 10 | 6 | 6 | 0 |
| 10 or more | 3 | 3 | 3 | 0 |

| arrivals since the last completion by agent 3 | Decisions | Real starts someone | Model starts someone | Mismatches |
|---|---|---|---|---|
| 0 | 568 | 568 | 568 | 0 |
| 1 | 441 | 441 | 412 | **29** |
| 2 | 412 | 412 | 382 | **30** |
| 3 | 330 | 325 | 283 | **42** |
| 4 | 258 | 250 | 228 | **22** |
| 5 | 222 | 207 | 200 | **7** |
| 6 | 161 | 144 | 141 | **3** |
| 7 | 147 | 121 | 121 | 0 |
| 8 | 116 | 92 | 92 | 0 |
| 9 | 105 | 77 | 77 | 0 |
| 10 or more | 1788 | 1248 | 1248 | 0 |

| starts by agent 1 since the last arrival | Decisions | Real starts someone | Model starts someone | Mismatches |
|---|---|---|---|---|
| 0 | 4036 | 3373 | 3240 | **133** |
| 1 | 465 | 465 | 465 | 0 |
| 2 | 43 | 43 | 43 | 0 |
| 3 | 4 | 4 | 4 | 0 |

| starts by agent 1 since the last start by agent 2 | Decisions | Real starts someone | Model starts someone | Mismatches |
|---|---|---|---|---|
| 0 | 2244 | 1832 | 1746 | **86** |
| 1 | 1617 | 1401 | 1362 | **39** |
| 2 | 507 | 479 | 473 | **6** |
| 3 | 130 | 123 | 121 | **2** |
| 4 | 36 | 36 | 36 | 0 |
| 5 | 11 | 11 | 11 | 0 |
| 6 | 2 | 2 | 2 | 0 |
| 7 | 1 | 1 | 1 | 0 |

| starts by agent 1 since the last start by agent 3 | Decisions | Real starts someone | Model starts someone | Mismatches |
|---|---|---|---|---|
| 0 | 797 | 797 | 797 | 0 |
| 1 | 854 | 849 | 821 | **28** |
| 2 | 610 | 596 | 548 | **48** |
| 3 | 339 | 311 | 276 | **35** |
| 4 | 211 | 175 | 162 | **13** |
| 5 | 173 | 124 | 119 | **5** |
| 6 | 123 | 91 | 88 | **3** |
| 7 | 120 | 82 | 82 | 0 |
| 8 | 110 | 75 | 74 | **1** |
| 9 | 114 | 84 | 84 | 0 |
| 10 or more | 1097 | 701 | 701 | 0 |

| starts by agent 1 since the last completion by agent 1 | Decisions | Real starts someone | Model starts someone | Mismatches |
|---|---|---|---|---|
| 0 | 1824 | 1824 | 1824 | 0 |
| 1 | 2724 | 2061 | 1928 | **133** |

| starts by agent 1 since the last completion by agent 2 | Decisions | Real starts someone | Model starts someone | Mismatches |
|---|---|---|---|---|
| 0 | 2759 | 2527 | 2500 | **27** |
| 1 | 1213 | 951 | 881 | **70** |
| 2 | 379 | 275 | 248 | **27** |
| 3 | 123 | 89 | 81 | **8** |
| 4 | 49 | 32 | 32 | 0 |
| 5 | 21 | 8 | 7 | **1** |
| 6 | 2 | 2 | 2 | 0 |
| 7 | 2 | 1 | 1 | 0 |

| starts by agent 1 since the last completion by agent 3 | Decisions | Real starts someone | Model starts someone | Mismatches |
|---|---|---|---|---|
| 0 | 1090 | 1090 | 1046 | **44** |
| 1 | 786 | 779 | 716 | **63** |
| 2 | 459 | 426 | 405 | **21** |
| 3 | 281 | 238 | 234 | **4** |
| 4 | 186 | 138 | 137 | **1** |
| 5 | 162 | 117 | 117 | 0 |
| 6 | 143 | 98 | 98 | 0 |
| 7 | 121 | 86 | 86 | 0 |
| 8 | 93 | 72 | 72 | 0 |
| 9 | 97 | 73 | 73 | 0 |
| 10 or more | 1130 | 768 | 768 | 0 |

| starts by agent 2 since the last arrival | Decisions | Real starts someone | Model starts someone | Mismatches |
|---|---|---|---|---|
| 0 | 4062 | 3399 | 3266 | **133** |
| 1 | 442 | 442 | 442 | 0 |
| 2 | 43 | 43 | 43 | 0 |
| 3 | 1 | 1 | 1 | 0 |

| starts by agent 2 since the last start by agent 1 | Decisions | Real starts someone | Model starts someone | Mismatches |
|---|---|---|---|---|
| 0 | 2319 | 2068 | 2021 | **47** |
| 1 | 1800 | 1443 | 1359 | **84** |
| 2 | 355 | 306 | 304 | **2** |
| 3 | 57 | 51 | 51 | 0 |
| 4 | 14 | 14 | 14 | 0 |
| 5 | 3 | 3 | 3 | 0 |

| starts by agent 2 since the last start by agent 3 | Decisions | Real starts someone | Model starts someone | Mismatches |
|---|---|---|---|---|
| 0 | 900 | 900 | 895 | **5** |
| 1 | 979 | 966 | 934 | **32** |
| 2 | 616 | 576 | 520 | **56** |
| 3 | 360 | 316 | 292 | **24** |
| 4 | 237 | 179 | 168 | **11** |
| 5 | 181 | 125 | 123 | **2** |
| 6 | 148 | 101 | 101 | 0 |
| 7 | 147 | 97 | 94 | **3** |
| 8 | 129 | 82 | 82 | 0 |
| 9 | 104 | 68 | 68 | 0 |
| 10 or more | 747 | 475 | 475 | 0 |

| starts by agent 2 since the last completion by agent 1 | Decisions | Real starts someone | Model starts someone | Mismatches |
|---|---|---|---|---|
| 0 | 3529 | 3278 | 3231 | **47** |
| 1 | 866 | 509 | 425 | **84** |
| 2 | 122 | 73 | 71 | **2** |
| 3 | 24 | 18 | 18 | 0 |
| 4 | 7 | 7 | 7 | 0 |

| starts by agent 2 since the last completion by agent 2 | Decisions | Real starts someone | Model starts someone | Mismatches |
|---|---|---|---|---|
| 0 | 2123 | 2123 | 2123 | 0 |
| 1 | 2425 | 1762 | 1629 | **133** |

| starts by agent 2 since the last completion by agent 3 | Decisions | Real starts someone | Model starts someone | Mismatches |
|---|---|---|---|---|
| 0 | 1261 | 1261 | 1217 | **44** |
| 1 | 848 | 824 | 748 | **76** |
| 2 | 443 | 392 | 379 | **13** |
| 3 | 285 | 222 | 222 | 0 |
| 4 | 208 | 145 | 145 | 0 |
| 5 | 172 | 122 | 122 | 0 |
| 6 | 163 | 118 | 118 | 0 |
| 7 | 151 | 104 | 104 | 0 |
| 8 | 118 | 78 | 78 | 0 |
| 9 | 97 | 70 | 70 | 0 |
| 10 or more | 802 | 549 | 549 | 0 |

| starts by agent 3 since the last arrival | Decisions | Real starts someone | Model starts someone | Mismatches |
|---|---|---|---|---|
| 0 | 4263 | 3600 | 3467 | **133** |
| 1 | 277 | 277 | 277 | 0 |
| 2 | 8 | 8 | 8 | 0 |

| starts by agent 3 since the last start by agent 1 | Decisions | Real starts someone | Model starts someone | Mismatches |
|---|---|---|---|---|
| 0 | 3766 | 3103 | 2970 | **133** |
| 1 | 729 | 729 | 729 | 0 |
| 2 | 50 | 50 | 50 | 0 |
| 3 | 3 | 3 | 3 | 0 |

| starts by agent 3 since the last start by agent 2 | Decisions | Real starts someone | Model starts someone | Mismatches |
|---|---|---|---|---|
| 0 | 3686 | 3023 | 2895 | **128** |
| 1 | 813 | 813 | 808 | **5** |
| 2 | 49 | 49 | 49 | 0 |

| starts by agent 3 since the last completion by agent 1 | Decisions | Real starts someone | Model starts someone | Mismatches |
|---|---|---|---|---|
| 0 | 4241 | 3578 | 3445 | **133** |
| 1 | 287 | 287 | 287 | 0 |
| 2 | 19 | 19 | 19 | 0 |
| 3 | 1 | 1 | 1 | 0 |

| starts by agent 3 since the last completion by agent 2 | Decisions | Real starts someone | Model starts someone | Mismatches |
|---|---|---|---|---|
| 0 | 4263 | 3600 | 3472 | **128** |
| 1 | 272 | 272 | 267 | **5** |
| 2 | 13 | 13 | 13 | 0 |

| starts by agent 3 since the last completion by agent 3 | Decisions | Real starts someone | Model starts someone | Mismatches |
|---|---|---|---|---|
| 0 | 2819 | 2156 | 2023 | **133** |
| 1 | 1729 | 1729 | 1729 | 0 |

| completions by agent 1 since the last arrival | Decisions | Real starts someone | Model starts someone | Mismatches |
|---|---|---|---|---|
| 0 | 3142 | 2479 | 2346 | **133** |
| 1 | 1251 | 1251 | 1251 | 0 |
| 2 | 141 | 141 | 141 | 0 |
| 3 | 14 | 14 | 14 | 0 |

| completions by agent 1 since the last start by agent 1 | Decisions | Real starts someone | Model starts someone | Mismatches |
|---|---|---|---|---|
| 0 | 2739 | 2076 | 1943 | **133** |
| 1 | 1809 | 1809 | 1809 | 0 |

| completions by agent 1 since the last start by agent 2 | Decisions | Real starts someone | Model starts someone | Mismatches |
|---|---|---|---|---|
| 0 | 1044 | 632 | 546 | **86** |
| 1 | 2396 | 2180 | 2141 | **39** |
| 2 | 811 | 783 | 777 | **6** |
| 3 | 213 | 206 | 204 | **2** |
| 4 | 59 | 59 | 59 | 0 |
| 5 | 20 | 20 | 20 | 0 |
| 6 | 3 | 3 | 3 | 0 |
| 7 | 2 | 2 | 2 | 0 |

| completions by agent 1 since the last start by agent 3 | Decisions | Real starts someone | Model starts someone | Mismatches |
|---|---|---|---|---|
| 0 | 338 | 333 | 333 | 0 |
| 1 | 979 | 973 | 945 | **28** |
| 2 | 778 | 766 | 718 | **48** |
| 3 | 421 | 394 | 359 | **35** |
| 4 | 264 | 220 | 207 | **13** |
| 5 | 180 | 132 | 127 | **5** |
| 6 | 128 | 100 | 97 | **3** |
| 7 | 117 | 79 | 79 | 0 |
| 8 | 119 | 84 | 83 | **1** |
| 9 | 110 | 80 | 80 | 0 |
| 10 or more | 1114 | 724 | 724 | 0 |

| completions by agent 1 since the last completion by agent 2 | Decisions | Real starts someone | Model starts someone | Mismatches |
|---|---|---|---|---|
| 0 | 2062 | 1767 | 1712 | **55** |
| 1 | 1697 | 1448 | 1395 | **53** |
| 2 | 559 | 484 | 466 | **18** |
| 3 | 158 | 134 | 128 | **6** |
| 4 | 51 | 35 | 34 | **1** |
| 5 | 14 | 11 | 11 | 0 |
| 6 | 6 | 5 | 5 | 0 |
| 7 | 1 | 1 | 1 | 0 |

| completions by agent 1 since the last completion by agent 3 | Decisions | Real starts someone | Model starts someone | Mismatches |
|---|---|---|---|---|
| 0 | 777 | 772 | 703 | **69** |
| 1 | 896 | 875 | 827 | **48** |
| 2 | 587 | 551 | 537 | **14** |
| 3 | 350 | 303 | 302 | **1** |
| 4 | 208 | 166 | 165 | **1** |
| 5 | 168 | 120 | 120 | 0 |
| 6 | 142 | 100 | 100 | 0 |
| 7 | 105 | 80 | 80 | 0 |
| 8 | 103 | 80 | 80 | 0 |
| 9 | 99 | 71 | 71 | 0 |
| 10 or more | 1113 | 767 | 767 | 0 |

| completions by agent 2 since the last arrival | Decisions | Real starts someone | Model starts someone | Mismatches |
|---|---|---|---|---|
| 0 | 3232 | 2569 | 2436 | **133** |
| 1 | 1186 | 1186 | 1186 | 0 |
| 2 | 123 | 123 | 123 | 0 |
| 3 | 7 | 7 | 7 | 0 |

| completions by agent 2 since the last start by agent 1 | Decisions | Real starts someone | Model starts someone | Mismatches |
|---|---|---|---|---|
| 0 | 1804 | 1373 | 1267 | **106** |
| 1 | 2100 | 1898 | 1872 | **26** |
| 2 | 539 | 510 | 509 | **1** |
| 3 | 83 | 82 | 82 | 0 |
| 4 | 16 | 16 | 16 | 0 |
| 5 | 6 | 6 | 6 | 0 |

| completions by agent 2 since the last start by agent 2 | Decisions | Real starts someone | Model starts someone | Mismatches |
|---|---|---|---|---|
| 0 | 2463 | 1800 | 1667 | **133** |
| 1 | 2085 | 2085 | 2085 | 0 |

| completions by agent 2 since the last start by agent 3 | Decisions | Real starts someone | Model starts someone | Mismatches |
|---|---|---|---|---|
| 0 | 339 | 330 | 325 | **5** |
| 1 | 1140 | 1125 | 1093 | **32** |
| 2 | 825 | 791 | 735 | **56** |
| 3 | 460 | 407 | 383 | **24** |
| 4 | 291 | 227 | 216 | **11** |
| 5 | 182 | 135 | 133 | **2** |
| 6 | 151 | 106 | 106 | 0 |
| 7 | 175 | 116 | 113 | **3** |
| 8 | 121 | 77 | 77 | 0 |
| 9 | 101 | 69 | 69 | 0 |
| 10 or more | 763 | 502 | 502 | 0 |

| completions by agent 2 since the last completion by agent 1 | Decisions | Real starts someone | Model starts someone | Mismatches |
|---|---|---|---|---|
| 0 | 2515 | 2143 | 2065 | **78** |
| 1 | 1672 | 1415 | 1362 | **53** |
| 2 | 296 | 266 | 264 | **2** |
| 3 | 49 | 45 | 45 | 0 |
| 4 | 13 | 13 | 13 | 0 |
| 5 | 3 | 3 | 3 | 0 |

| completions by agent 2 since the last completion by agent 3 | Decisions | Real starts someone | Model starts someone | Mismatches |
|---|---|---|---|---|
| 0 | 878 | 862 | 777 | **85** |
| 1 | 1052 | 1002 | 962 | **40** |
| 2 | 583 | 535 | 527 | **8** |
| 3 | 334 | 272 | 272 | 0 |
| 4 | 241 | 179 | 179 | 0 |
| 5 | 168 | 123 | 123 | 0 |
| 6 | 156 | 114 | 114 | 0 |
| 7 | 152 | 108 | 108 | 0 |
| 8 | 105 | 73 | 73 | 0 |
| 9 | 89 | 62 | 62 | 0 |
| 10 or more | 790 | 555 | 555 | 0 |

| completions by agent 3 since the last arrival | Decisions | Real starts someone | Model starts someone | Mismatches |
|---|---|---|---|---|
| 0 | 3980 | 3317 | 3184 | **133** |
| 1 | 551 | 551 | 551 | 0 |
| 2 | 17 | 17 | 17 | 0 |

| completions by agent 3 since the last start by agent 1 | Decisions | Real starts someone | Model starts someone | Mismatches |
|---|---|---|---|---|
| 0 | 3473 | 2810 | 2721 | **89** |
| 1 | 984 | 984 | 940 | **44** |
| 2 | 86 | 86 | 86 | 0 |
| 3 | 5 | 5 | 5 | 0 |

| completions by agent 3 since the last start by agent 2 | Decisions | Real starts someone | Model starts someone | Mismatches |
|---|---|---|---|---|
| 0 | 3325 | 2662 | 2573 | **89** |
| 1 | 1131 | 1131 | 1089 | **42** |
| 2 | 92 | 92 | 90 | **2** |

| completions by agent 3 since the last start by agent 3 | Decisions | Real starts someone | Model starts someone | Mismatches |
|---|---|---|---|---|
| 0 | 2456 | 2225 | 2225 | 0 |
| 1 | 2092 | 1660 | 1527 | **133** |

| completions by agent 3 since the last completion by agent 1 | Decisions | Real starts someone | Model starts someone | Mismatches |
|---|---|---|---|---|
| 0 | 3802 | 3139 | 3075 | **64** |
| 1 | 696 | 696 | 627 | **69** |
| 2 | 47 | 47 | 47 | 0 |
| 3 | 3 | 3 | 3 | 0 |

| completions by agent 3 since the last completion by agent 2 | Decisions | Real starts someone | Model starts someone | Mismatches |
|---|---|---|---|---|
| 0 | 3724 | 3068 | 3020 | **48** |
| 1 | 793 | 786 | 703 | **83** |
| 2 | 31 | 31 | 29 | **2** |

**C1 by two quantities.** Of all pairs of these quantities, free agents and time since the last completion by agent 3 (min) together predict the real decisions best (99.0% on days not used to fit the cells). Each cell: real starts / decisions, and model starts if different.

| time since the last completion by agent 3 (min) \ free agents | 1 | 2 | 1, 2 | 3 | 1, 3 | 2, 3 | 1, 2, 3 |
|---|---|---|---|---|---|---|---|
| none today | 31/31 | 29/29 |  | 15/246 | 136/136 | 205/205 | 140/140 |
| 0.0–0.5 | 50/50 | 49/49 |  | 350/350 (model **334**) | 6/6 | 14/14 | 9/9 |
| 0.5–1.0 | 52/52 | 53/53 | 1/1 | 18/18 (model **0**) | 6/6 | 7/7 | 6/6 |
| 1.0–1.5 | 49/49 | 55/55 | 3/3 | 13/13 (model **0**) | 8/8 | 6/6 | 10/10 |
| 1.5–2.0 | 51/51 | 51/51 | 1/1 | 4/4 (model **0**) | 7/7 | 12/12 | 8/8 |
| 2.0–2.5 | 53/53 | 55/55 | 5/5 | 10/10 (model **0**) | 4/4 | 11/11 | 8/8 |
| 2.5–3.0 | 45/45 | 46/46 | 5/5 | 4/4 (model **0**) | 3/3 | 9/9 | 14/14 |
| 3.0–3.5 | 34/34 | 51/51 | 5/5 | 5/5 (model **0**) | 4/4 | 9/9 | 9/9 |
| 3.5–4.0 | 46/46 | 37/37 | 9/9 | 6/6 (model **0**) | 1/1 | 11/11 | 8/8 |
| 4.0–4.5 | 40/40 | 38/38 |  | 5/5 (model **0**) | 1/1 | 12/12 | 15/15 |
| 4.5–5.0 | 41/41 | 43/43 | 7/7 | 6/6 (model **0**) | 1/1 | 7/7 | 6/6 |
| 5.0–5.5 | 31/31 | 33/33 | 3/3 | 4/4 (model **0**) | 1/1 | 8/8 | 8/8 |
| 5.5–6.0 | 21/21 | 30/30 | 3/3 | 9/9 (model **0**) | 4/4 | 5/5 | 1/1 |
| 6.0–6.5 | 25/25 | 11/11 | 3/3 | 6/6 (model **0**) | 2/2 | 10/10 | 7/7 |
| 6.5–7.0 | 20/20 | 22/22 | 8/8 | 9/9 (model **0**) | 3/3 | 4/4 | 9/9 |
| 7.0–7.5 | 17/17 | 18/18 | 6/6 | 5/5 (model **0**) | 4/4 | 5/5 | 3/3 |
| 7.5–8.0 | 13/13 | 14/14 | 2/2 | 2/2 (model **0**) | 1/1 | 4/4 | 6/6 |
| 8.0–8.5 | 11/11 | 13/13 | 4/4 | 2/2 (model **0**) | 1/1 | 6/6 | 2/2 |
| 8.5–9.0 | 14/14 | 20/20 | 2/2 | 3/3 (model **0**) |  | 5/5 | 3/3 |
| 9.0–9.5 | 16/16 | 9/9 | 1/1 | 5/5 (model **0**) | 2/2 | 2/2 | 2/2 |
| 9.5–10.0 | 7/7 | 13/13 | 5/5 | 1/1 (model **0**) |  | 5/5 | 5/5 |
| 10 or more | 137/137 | 144/144 | 18/18 | 29/461 | 252/252 | 359/359 | 203/203 |

**Example mismatches** (time in minutes from the period start; ids as in events.csv)

| Component | Day | Period | Time | Waiting (longest wait) | Free agents | What differed |
|---|---|---|---|---|---|---|
| C1 start or wait | 1 | 7 | 3.037 | 1 (0.00) | 3 | real: agent 3 starts customer 2; model: nobody starts |
| C1 start or wait | 1 | 7 | 11.441 | 1 (0.00) | 3 | real: agent 3 starts customer 7; model: nobody starts |
| C1 start or wait | 1 | 7 | 29.807 | 1 (0.00) | 3 | real: agent 3 starts customer 13; model: nobody starts |
| C1 start or wait | 1 | 8 | 13.113 | 1 (0.00) | 3 | real: agent 3 starts customer 6; model: nobody starts |
| C1 start or wait | 1 | 8 | 21.330 | 1 (0.00) | 3 | real: agent 3 starts customer 11; model: nobody starts |
| C1 start or wait | 1 | 10 | 14.790 | 1 (0.00) | 3 | real: agent 3 starts customer 10; model: nobody starts |

### Part 2. Input models: subtrace-conditional

Test: univariate W1. Data: days 1–15, 240 periods. Runs per period and configuration: 50. p-values: calibrated null from 20 refits of fit.py; Holm-adjusted across the tested configurations for each output.

W measures how far the PIT values are from uniform. Compare it with "95% if correct", the value W stays below 95% of the time when the model is right.

| Configuration | Output | W | 95% if correct | p-value (Holm) | Mean PIT |
|---|---|---|---|---|---|
| all simulated | y1 | 0.091 | 0.043 | 0.003 | 0.41 |
| all simulated | y2 | 0.061 | 0.039 | 0.003 | 0.44 |
| all simulated | y3 | 0.072 | 0.045 | 0.003 | 0.43 |
| all simulated | y4 | 0.078 | 0.046 | 0.003 | 0.42 |
| arrivals sim, service hist | y1 | 0.058 | 0.042 | 0.006 | 0.45 |
| arrivals sim, service hist | y2 | 0.116 | 0.035 | 0.003 | 0.62 |
| arrivals sim, service hist | y3 | 0.053 | 0.042 | 0.012 | 0.45 |
| arrivals sim, service hist | y4 | 0.046 | 0.049 | 0.062 | 0.46 |
| arrivals hist, service sim | y1 | 0.118 | 0.043 | 0.003 | 0.38 |
| arrivals hist, service sim | y2 | 0.084 | 0.038 | 0.003 | 0.42 |
| arrivals hist, service sim | y3 | 0.093 | 0.043 | 0.003 | 0.41 |
| arrivals hist, service sim | y4 | 0.130 | 0.045 | 0.003 | 0.37 |

Mean PIT: about 0.5 if the model is right; above 0.5, the model underpredicts that output; below 0.5, it overpredicts.

**Importance scores** (shares, sum to 1; read with the W values):

| Output | Arrivals | Service | Logic |
|---|---|---|---|
| y1 | 0.18 | 0.05 | 0.77 |
| y2 | 0.03 | 0.20 | 0.77 |
| y3 | 0.04 | 0.17 | 0.78 |
| y4 | 0.14 | 0.72 | 0.14 |
### Part 3. Input streams, checked directly

Each recorded input stream is compared with what the model itself generates for it: the model was run 20 times from every recorded state with all inputs simulated. Arrivals: the number of calls per period of the day, recorded against the model (Poisson test). Service: the requirements of the calls each agent starts, recorded against the model (two-sample Kolmogorov-Smirnov). p-values are Holm-adjusted across all streams. The logic does not enter this part, so it can be read even when Part 1 shows mismatches.

**Arrivals:** 16 periods, 0 rejected.

| Service stream | Recorded calls | Model calls | Mean (recorded / model) | Median | 90th percentile | KS D | p-value (Holm) |
|---|---|---|---|---|---|---|---|
| service, agent 1 | 1824 | 33859 | 3.036 / 3.43 | 2.664 / 2.956 | 4.995 / 5.921 | 0.0886 | **0.000** |
| service, agent 2 | 1550 | 30704 | 3.025 / 3.396 | 2.74 / 2.944 | 5.02 / 5.876 | 0.0826 | **0.000** |
| service, agent 3 | 511 | 12652 | 6.088 / 3.392 | 5.41 / 2.947 | 10.243 / 5.825 | 0.4765 | **0.000** |

