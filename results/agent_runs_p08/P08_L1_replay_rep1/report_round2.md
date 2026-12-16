## Validation results (round2)

Data: days 1–15.

### Part 1. Logic: step replay

Every instant with a real event was replayed: the simulator was started in the recorded state just before it, with the recorded inputs, and run to the next recorded event. Steps: 10504; steps with a mismatch: 1.

| Component | Decisions checked | Mismatches |
|---|---|---|
| C1 start or idle | 8098 | 0 |
| C2 type choice | 1050 | **1** |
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
| 1 | 577 | 163 | 163 | 0 |
| 2 | 257 | 95 | 95 | 0 |
| 3 | 90 | 39 | 39 | 0 |
| 4 | 80 | 43 | 43 | 0 |
| 5 | 28 | 14 | 13 | **1** |
| 6 | 13 | 6 | 6 | 0 |
| 7 | 5 | 2 | 2 | 0 |

| Standard waiting | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 1 | 476 | 87 | 87 | 0 |
| 2 | 316 | 130 | 130 | 0 |
| 3 | 163 | 83 | 82 | **1** |
| 4 | 64 | 41 | 41 | 0 |
| 5 | 21 | 14 | 14 | 0 |
| 6 | 9 | 6 | 6 | 0 |
| 7 | 1 | 1 | 1 | 0 |

| longest Premium wait (min) | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0.0–0.5 | 166 | 35 | 35 | 0 |
| 0.5–1.0 | 156 | 26 | 26 | 0 |
| 1.0–1.5 | 167 | 52 | 52 | 0 |
| 1.5–2.0 | 105 | 31 | 31 | 0 |
| 2.0–2.5 | 95 | 35 | 35 | 0 |
| 2.5–3.0 | 66 | 26 | 26 | 0 |
| 3.0–3.5 | 58 | 34 | 34 | 0 |
| 3.5–4.0 | 45 | 24 | 23 | **1** |
| 4.0–4.5 | 36 | 18 | 18 | 0 |
| 4.5–5.0 | 33 | 23 | 23 | 0 |
| 5.0–5.5 | 22 | 8 | 8 | 0 |
| 5.5–6.0 | 20 | 12 | 12 | 0 |
| 6.0–6.5 | 20 | 11 | 11 | 0 |
| 6.5–7.0 | 16 | 6 | 6 | 0 |
| 7.0–7.5 | 13 | 7 | 7 | 0 |
| 7.5–8.0 | 11 | 5 | 5 | 0 |
| 8.0–8.5 | 13 | 6 | 6 | 0 |
| 8.5–9.0 | 4 | 2 | 2 | 0 |
| 9.0–9.5 | 1 | 0 | 0 | 0 |
| 10.0–10.5 | 2 | 1 | 1 | 0 |
| 11.0–11.5 | 1 | 0 | 0 | 0 |

| longest Standard wait (min) | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0.0–0.5 | 115 | 0 | 0 | 0 |
| 0.5–1.0 | 137 | 0 | 0 | 0 |
| 1.0–1.5 | 183 | 0 | 0 | 0 |
| 1.5–2.0 | 155 | 0 | 0 | 0 |
| 2.0–2.5 | 148 | 119 | 119 | 0 |
| 2.5–3.0 | 133 | 106 | 106 | 0 |
| 3.0–3.5 | 78 | 60 | 60 | 0 |
| 3.5–4.0 | 50 | 34 | 34 | 0 |
| 4.0–4.5 | 34 | 27 | 27 | 0 |
| 4.5–5.0 | 11 | 10 | 10 | 0 |
| 5.0–5.5 | 5 | 5 | 4 | **1** |
| 6.0–6.5 | 1 | 1 | 1 | 0 |

| time since the last Premium arrival (min) | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0.0–0.5 | 318 | 99 | 99 | 0 |
| 0.5–1.0 | 224 | 58 | 57 | **1** |
| 1.0–1.5 | 177 | 57 | 57 | 0 |
| 1.5–2.0 | 127 | 46 | 46 | 0 |
| 2.0–2.5 | 76 | 33 | 33 | 0 |
| 2.5–3.0 | 36 | 18 | 18 | 0 |
| 3.0–3.5 | 32 | 19 | 19 | 0 |
| 3.5–4.0 | 21 | 11 | 11 | 0 |
| 4.0–4.5 | 15 | 10 | 10 | 0 |
| 4.5–5.0 | 11 | 4 | 4 | 0 |
| 5.0–5.5 | 6 | 3 | 3 | 0 |
| 5.5–6.0 | 4 | 3 | 3 | 0 |
| 6.0–6.5 | 2 | 1 | 1 | 0 |
| 6.5–7.0 | 1 | 0 | 0 | 0 |

| time since the last Standard arrival (min) | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0.0–0.5 | 328 | 88 | 88 | 0 |
| 0.5–1.0 | 255 | 66 | 66 | 0 |
| 1.0–1.5 | 186 | 45 | 45 | 0 |
| 1.5–2.0 | 126 | 45 | 45 | 0 |
| 2.0–2.5 | 67 | 53 | 53 | 0 |
| 2.5–3.0 | 47 | 36 | 36 | 0 |
| 3.0–3.5 | 23 | 17 | 17 | 0 |
| 3.5–4.0 | 12 | 7 | 7 | 0 |
| 4.0–4.5 | 2 | 1 | 1 | 0 |
| 4.5–5.0 | 4 | 4 | 3 | **1** |

| time since the last Premium start (min) | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0.0–0.5 | 112 | 15 | 15 | 0 |
| 0.5–1.0 | 140 | 33 | 32 | **1** |
| 1.0–1.5 | 115 | 39 | 39 | 0 |
| 1.5–2.0 | 124 | 46 | 46 | 0 |
| 2.0–2.5 | 124 | 41 | 41 | 0 |
| 2.5–3.0 | 92 | 41 | 41 | 0 |
| 3.0–3.5 | 69 | 32 | 32 | 0 |
| 3.5–4.0 | 50 | 22 | 22 | 0 |
| 4.0–4.5 | 53 | 22 | 22 | 0 |
| 4.5–5.0 | 31 | 14 | 14 | 0 |
| 5.0–5.5 | 28 | 9 | 9 | 0 |
| 5.5–6.0 | 20 | 12 | 12 | 0 |
| 6.0–6.5 | 17 | 9 | 9 | 0 |
| 6.5–7.0 | 13 | 5 | 5 | 0 |
| 7.0–7.5 | 9 | 6 | 6 | 0 |
| 7.5–8.0 | 6 | 1 | 1 | 0 |
| 8.0–8.5 | 12 | 4 | 4 | 0 |
| 8.5–9.0 | 8 | 3 | 3 | 0 |
| 9.0–9.5 | 5 | 2 | 2 | 0 |
| 9.5–10.0 | 2 | 0 | 0 | 0 |
| 10 or more | 20 | 6 | 6 | 0 |

| time since the last Standard start (min) | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0.0–0.5 | 102 | 41 | 41 | 0 |
| 0.5–1.0 | 135 | 54 | 54 | 0 |
| 1.0–1.5 | 181 | 64 | 64 | 0 |
| 1.5–2.0 | 151 | 55 | 55 | 0 |
| 2.0–2.5 | 135 | 47 | 47 | 0 |
| 2.5–3.0 | 98 | 29 | 29 | 0 |
| 3.0–3.5 | 71 | 14 | 14 | 0 |
| 3.5–4.0 | 56 | 15 | 14 | **1** |
| 4.0–4.5 | 31 | 9 | 9 | 0 |
| 4.5–5.0 | 31 | 11 | 11 | 0 |
| 5.0–5.5 | 18 | 8 | 8 | 0 |
| 5.5–6.0 | 12 | 5 | 5 | 0 |
| 6.0–6.5 | 7 | 2 | 2 | 0 |
| 6.5–7.0 | 3 | 1 | 1 | 0 |
| 7.0–7.5 | 6 | 3 | 3 | 0 |
| 7.5–8.0 | 4 | 3 | 3 | 0 |
| 8.0–8.5 | 1 | 0 | 0 | 0 |
| 8.5–9.0 | 3 | 0 | 0 | 0 |
| 9.0–9.5 | 2 | 0 | 0 | 0 |
| 10 or more | 3 | 1 | 1 | 0 |

| time since the last Premium completion (min) | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0.0–0.5 | 526 | 188 | 187 | **1** |
| 0.5–1.0 | 73 | 23 | 23 | 0 |
| 1.0–1.5 | 66 | 21 | 21 | 0 |
| 1.5–2.0 | 57 | 21 | 21 | 0 |
| 2.0–2.5 | 67 | 24 | 24 | 0 |
| 2.5–3.0 | 49 | 19 | 19 | 0 |
| 3.0–3.5 | 33 | 11 | 11 | 0 |
| 3.5–4.0 | 22 | 11 | 11 | 0 |
| 4.0–4.5 | 30 | 9 | 9 | 0 |
| 4.5–5.0 | 21 | 7 | 7 | 0 |
| 5.0–5.5 | 17 | 4 | 4 | 0 |
| 5.5–6.0 | 10 | 1 | 1 | 0 |
| 6.0–6.5 | 17 | 6 | 6 | 0 |
| 6.5–7.0 | 7 | 3 | 3 | 0 |
| 7.0–7.5 | 9 | 1 | 1 | 0 |
| 7.5–8.0 | 5 | 3 | 3 | 0 |
| 8.0–8.5 | 7 | 2 | 2 | 0 |
| 8.5–9.0 | 2 | 1 | 1 | 0 |
| 9.0–9.5 | 12 | 1 | 1 | 0 |
| 9.5–10.0 | 2 | 0 | 0 | 0 |
| 10 or more | 18 | 6 | 6 | 0 |

| time since the last Standard completion (min) | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0.0–0.5 | 634 | 203 | 203 | 0 |
| 0.5–1.0 | 57 | 17 | 17 | 0 |
| 1.0–1.5 | 69 | 24 | 24 | 0 |
| 1.5–2.0 | 73 | 33 | 32 | **1** |
| 2.0–2.5 | 43 | 11 | 11 | 0 |
| 2.5–3.0 | 51 | 24 | 24 | 0 |
| 3.0–3.5 | 43 | 17 | 17 | 0 |
| 3.5–4.0 | 24 | 10 | 10 | 0 |
| 4.0–4.5 | 13 | 6 | 6 | 0 |
| 4.5–5.0 | 14 | 3 | 3 | 0 |
| 5.0–5.5 | 8 | 4 | 4 | 0 |
| 5.5–6.0 | 5 | 3 | 3 | 0 |
| 6.0–6.5 | 3 | 2 | 2 | 0 |
| 6.5–7.0 | 6 | 3 | 3 | 0 |
| 7.0–7.5 | 2 | 0 | 0 | 0 |
| 7.5–8.0 | 1 | 0 | 0 | 0 |
| 8.0–8.5 | 2 | 2 | 2 | 0 |
| 9.5–10.0 | 1 | 0 | 0 | 0 |
| 10 or more | 1 | 0 | 0 | 0 |

| time since the last Premium hang-up (min) | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| none today | 395 | 120 | 119 | **1** |
| 0.0–0.5 | 20 | 14 | 14 | 0 |
| 0.5–1.0 | 10 | 5 | 5 | 0 |
| 1.0–1.5 | 13 | 5 | 5 | 0 |
| 1.5–2.0 | 18 | 8 | 8 | 0 |
| 2.0–2.5 | 11 | 2 | 2 | 0 |
| 2.5–3.0 | 11 | 5 | 5 | 0 |
| 3.0–3.5 | 7 | 2 | 2 | 0 |
| 3.5–4.0 | 7 | 4 | 4 | 0 |
| 4.0–4.5 | 10 | 4 | 4 | 0 |
| 4.5–5.0 | 8 | 2 | 2 | 0 |
| 5.0–5.5 | 8 | 2 | 2 | 0 |
| 5.5–6.0 | 5 | 2 | 2 | 0 |
| 6.0–6.5 | 1 | 0 | 0 | 0 |
| 6.5–7.0 | 6 | 4 | 4 | 0 |
| 7.0–7.5 | 6 | 3 | 3 | 0 |
| 7.5–8.0 | 8 | 4 | 4 | 0 |
| 8.0–8.5 | 5 | 2 | 2 | 0 |
| 8.5–9.0 | 5 | 3 | 3 | 0 |
| 9.0–9.5 | 5 | 2 | 2 | 0 |
| 9.5–10.0 | 5 | 0 | 0 | 0 |
| 10 or more | 486 | 169 | 169 | 0 |

| time since the last Standard hang-up (min) | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| none today | 46 | 0 | 0 | 0 |
| 0.0–0.5 | 88 | 49 | 49 | 0 |
| 0.5–1.0 | 79 | 49 | 49 | 0 |
| 1.0–1.5 | 61 | 34 | 34 | 0 |
| 1.5–2.0 | 48 | 28 | 28 | 0 |
| 2.0–2.5 | 42 | 20 | 20 | 0 |
| 2.5–3.0 | 52 | 23 | 23 | 0 |
| 3.0–3.5 | 31 | 14 | 14 | 0 |
| 3.5–4.0 | 34 | 20 | 20 | 0 |
| 4.0–4.5 | 43 | 15 | 15 | 0 |
| 4.5–5.0 | 34 | 15 | 15 | 0 |
| 5.0–5.5 | 30 | 16 | 16 | 0 |
| 5.5–6.0 | 21 | 11 | 11 | 0 |
| 6.0–6.5 | 23 | 6 | 6 | 0 |
| 6.5–7.0 | 24 | 15 | 15 | 0 |
| 7.0–7.5 | 15 | 3 | 3 | 0 |
| 7.5–8.0 | 30 | 11 | 11 | 0 |
| 8.0–8.5 | 20 | 10 | 10 | 0 |
| 8.5–9.0 | 14 | 5 | 5 | 0 |
| 9.0–9.5 | 20 | 8 | 8 | 0 |
| 9.5–10.0 | 17 | 9 | 9 | 0 |
| 10 or more | 278 | 1 | 0 | **1** |

| Premium arrivals since the last Standard arrival | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 560 | 180 | 180 | 0 |
| 1 | 343 | 116 | 116 | 0 |
| 2 | 103 | 43 | 43 | 0 |
| 3 | 32 | 19 | 19 | 0 |
| 4 | 9 | 2 | 2 | 0 |
| 5 | 1 | 1 | 1 | 0 |
| 6 | 1 | 0 | 0 | 0 |
| 7 | 1 | 1 | 0 | **1** |

| Premium arrivals since the last Premium start | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 268 | 86 | 86 | 0 |
| 1 | 534 | 167 | 166 | **1** |
| 2 | 162 | 66 | 66 | 0 |
| 3 | 52 | 27 | 27 | 0 |
| 4 | 22 | 12 | 12 | 0 |
| 5 | 9 | 2 | 2 | 0 |
| 6 | 3 | 2 | 2 | 0 |

| Premium arrivals since the last Standard start | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 244 | 133 | 133 | 0 |
| 1 | 362 | 117 | 117 | 0 |
| 2 | 208 | 48 | 48 | 0 |
| 3 | 115 | 29 | 29 | 0 |
| 4 | 60 | 17 | 16 | **1** |
| 5 | 37 | 10 | 10 | 0 |
| 6 | 13 | 4 | 4 | 0 |
| 7 | 7 | 2 | 2 | 0 |
| 8 | 1 | 1 | 1 | 0 |
| 10 or more | 3 | 1 | 1 | 0 |

| Premium arrivals since the last Premium completion | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 593 | 222 | 221 | **1** |
| 1 | 231 | 81 | 81 | 0 |
| 2 | 135 | 32 | 32 | 0 |
| 3 | 63 | 15 | 15 | 0 |
| 4 | 21 | 8 | 8 | 0 |
| 5 | 7 | 4 | 4 | 0 |

| Premium arrivals since the last Standard completion | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 707 | 242 | 242 | 0 |
| 1 | 160 | 52 | 52 | 0 |
| 2 | 81 | 30 | 30 | 0 |
| 3 | 62 | 19 | 19 | 0 |
| 4 | 24 | 13 | 12 | **1** |
| 5 | 11 | 3 | 3 | 0 |
| 6 | 3 | 2 | 2 | 0 |
| 8 | 1 | 1 | 1 | 0 |
| 10 or more | 1 | 0 | 0 | 0 |

| Premium arrivals since the last Premium hang-up | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 54 | 31 | 31 | 0 |
| 1 | 36 | 14 | 14 | 0 |
| 2 | 25 | 6 | 6 | 0 |
| 3 | 27 | 9 | 9 | 0 |
| 4 | 26 | 10 | 10 | 0 |
| 5 | 31 | 15 | 15 | 0 |
| 6 | 23 | 3 | 3 | 0 |
| 7 | 31 | 16 | 16 | 0 |
| 8 | 15 | 8 | 8 | 0 |
| 9 | 12 | 2 | 2 | 0 |
| 10 or more | 770 | 248 | 247 | **1** |

| Premium arrivals since the last Standard hang-up | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 175 | 102 | 102 | 0 |
| 1 | 188 | 101 | 101 | 0 |
| 2 | 113 | 45 | 45 | 0 |
| 3 | 119 | 43 | 43 | 0 |
| 4 | 97 | 34 | 34 | 0 |
| 5 | 44 | 8 | 8 | 0 |
| 6 | 58 | 17 | 17 | 0 |
| 7 | 34 | 7 | 7 | 0 |
| 8 | 29 | 4 | 4 | 0 |
| 9 | 25 | 0 | 0 | 0 |
| 10 or more | 168 | 1 | 0 | **1** |

| Standard arrivals since the last Premium arrival | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 490 | 182 | 181 | **1** |
| 1 | 333 | 73 | 73 | 0 |
| 2 | 135 | 60 | 60 | 0 |
| 3 | 55 | 24 | 24 | 0 |
| 4 | 25 | 12 | 12 | 0 |
| 5 | 6 | 5 | 5 | 0 |
| 6 | 6 | 6 | 6 | 0 |

| Standard arrivals since the last Premium start | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 252 | 85 | 84 | **1** |
| 1 | 283 | 83 | 83 | 0 |
| 2 | 172 | 63 | 63 | 0 |
| 3 | 111 | 30 | 30 | 0 |
| 4 | 92 | 39 | 39 | 0 |
| 5 | 43 | 23 | 23 | 0 |
| 6 | 35 | 10 | 10 | 0 |
| 7 | 26 | 12 | 12 | 0 |
| 8 | 14 | 6 | 6 | 0 |
| 9 | 5 | 3 | 3 | 0 |
| 10 or more | 17 | 8 | 8 | 0 |

| Standard arrivals since the last Standard start | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 250 | 131 | 130 | **1** |
| 1 | 449 | 107 | 107 | 0 |
| 2 | 198 | 58 | 58 | 0 |
| 3 | 98 | 38 | 38 | 0 |
| 4 | 36 | 15 | 15 | 0 |
| 5 | 13 | 9 | 9 | 0 |
| 6 | 5 | 3 | 3 | 0 |
| 7 | 1 | 1 | 1 | 0 |

| Standard arrivals since the last Premium completion | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 604 | 227 | 226 | **1** |
| 1 | 148 | 45 | 45 | 0 |
| 2 | 101 | 35 | 35 | 0 |
| 3 | 53 | 11 | 11 | 0 |
| 4 | 33 | 5 | 5 | 0 |
| 5 | 42 | 13 | 13 | 0 |
| 6 | 25 | 10 | 10 | 0 |
| 7 | 11 | 1 | 1 | 0 |
| 8 | 13 | 5 | 5 | 0 |
| 9 | 4 | 2 | 2 | 0 |
| 10 or more | 16 | 8 | 8 | 0 |

| Standard arrivals since the last Standard completion | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 705 | 243 | 242 | **1** |
| 1 | 158 | 48 | 48 | 0 |
| 2 | 93 | 31 | 31 | 0 |
| 3 | 56 | 19 | 19 | 0 |
| 4 | 24 | 13 | 13 | 0 |
| 5 | 7 | 2 | 2 | 0 |
| 6 | 4 | 4 | 4 | 0 |
| 7 | 3 | 2 | 2 | 0 |

| Standard arrivals since the last Premium hang-up | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 35 | 20 | 20 | 0 |
| 1 | 40 | 14 | 14 | 0 |
| 2 | 28 | 12 | 12 | 0 |
| 3 | 20 | 8 | 8 | 0 |
| 4 | 12 | 4 | 4 | 0 |
| 5 | 17 | 4 | 4 | 0 |
| 6 | 18 | 9 | 9 | 0 |
| 7 | 16 | 5 | 5 | 0 |
| 8 | 9 | 6 | 6 | 0 |
| 9 | 16 | 5 | 5 | 0 |
| 10 or more | 839 | 275 | 274 | **1** |

| Standard arrivals since the last Standard hang-up | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 174 | 115 | 115 | 0 |
| 1 | 152 | 60 | 60 | 0 |
| 2 | 123 | 55 | 55 | 0 |
| 3 | 101 | 39 | 39 | 0 |
| 4 | 85 | 38 | 38 | 0 |
| 5 | 71 | 29 | 29 | 0 |
| 6 | 43 | 12 | 11 | **1** |
| 7 | 41 | 5 | 5 | 0 |
| 8 | 27 | 6 | 6 | 0 |
| 9 | 29 | 2 | 2 | 0 |
| 10 or more | 204 | 1 | 1 | 0 |

| Premium starts since the last Premium arrival | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 782 | 276 | 275 | **1** |
| 1 | 208 | 64 | 64 | 0 |
| 2 | 48 | 18 | 18 | 0 |
| 3 | 11 | 3 | 3 | 0 |
| 4 | 1 | 1 | 1 | 0 |

| Premium starts since the last Standard arrival | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 798 | 277 | 277 | 0 |
| 1 | 204 | 59 | 59 | 0 |
| 2 | 38 | 19 | 19 | 0 |
| 3 | 9 | 6 | 6 | 0 |
| 4 | 1 | 1 | 0 | **1** |

| Premium starts since the last Standard start | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 551 | 227 | 227 | 0 |
| 1 | 247 | 59 | 59 | 0 |
| 2 | 132 | 37 | 37 | 0 |
| 3 | 70 | 23 | 23 | 0 |
| 4 | 31 | 7 | 6 | **1** |
| 5 | 13 | 8 | 8 | 0 |
| 6 | 2 | 0 | 0 | 0 |
| 7 | 2 | 0 | 0 | 0 |
| 8 | 1 | 0 | 0 | 0 |
| 9 | 1 | 1 | 1 | 0 |

| Premium starts since the last Premium completion | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 729 | 274 | 273 | **1** |
| 1 | 264 | 68 | 68 | 0 |
| 2 | 57 | 20 | 20 | 0 |

| Premium starts since the last Standard completion | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 711 | 241 | 241 | 0 |
| 1 | 211 | 79 | 79 | 0 |
| 2 | 87 | 23 | 22 | **1** |
| 3 | 25 | 14 | 14 | 0 |
| 4 | 9 | 3 | 3 | 0 |
| 5 | 2 | 0 | 0 | 0 |
| 6 | 1 | 0 | 0 | 0 |
| 7 | 2 | 1 | 1 | 0 |
| 8 | 2 | 1 | 1 | 0 |

| Premium starts since the last Premium hang-up | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 56 | 32 | 32 | 0 |
| 1 | 34 | 11 | 11 | 0 |
| 2 | 36 | 16 | 16 | 0 |
| 3 | 23 | 8 | 8 | 0 |
| 4 | 21 | 3 | 3 | 0 |
| 5 | 28 | 14 | 14 | 0 |
| 6 | 33 | 11 | 11 | 0 |
| 7 | 21 | 9 | 9 | 0 |
| 8 | 16 | 5 | 5 | 0 |
| 9 | 20 | 4 | 4 | 0 |
| 10 or more | 762 | 249 | 248 | **1** |

| Premium starts since the last Standard hang-up | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 306 | 179 | 179 | 0 |
| 1 | 157 | 75 | 75 | 0 |
| 2 | 112 | 37 | 37 | 0 |
| 3 | 101 | 34 | 34 | 0 |
| 4 | 67 | 16 | 16 | 0 |
| 5 | 62 | 18 | 18 | 0 |
| 6 | 33 | 0 | 0 | 0 |
| 7 | 24 | 2 | 2 | 0 |
| 8 | 20 | 0 | 0 | 0 |
| 9 | 25 | 1 | 0 | **1** |
| 10 or more | 143 | 0 | 0 | 0 |

| Standard starts since the last Premium arrival | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 806 | 229 | 228 | **1** |
| 1 | 148 | 90 | 90 | 0 |
| 2 | 68 | 28 | 28 | 0 |
| 3 | 18 | 9 | 9 | 0 |
| 4 | 7 | 4 | 4 | 0 |
| 5 | 2 | 1 | 1 | 0 |
| 6 | 1 | 1 | 1 | 0 |

| Standard starts since the last Standard arrival | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 800 | 231 | 231 | 0 |
| 1 | 196 | 96 | 95 | **1** |
| 2 | 45 | 26 | 26 | 0 |
| 3 | 7 | 7 | 7 | 0 |
| 4 | 2 | 2 | 2 | 0 |

| Standard starts since the last Premium start | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 499 | 135 | 134 | **1** |
| 1 | 214 | 97 | 97 | 0 |
| 2 | 134 | 54 | 54 | 0 |
| 3 | 84 | 30 | 30 | 0 |
| 4 | 52 | 17 | 17 | 0 |
| 5 | 25 | 12 | 12 | 0 |
| 6 | 20 | 9 | 9 | 0 |
| 7 | 9 | 4 | 4 | 0 |
| 8 | 6 | 1 | 1 | 0 |
| 9 | 3 | 1 | 1 | 0 |
| 10 or more | 4 | 2 | 2 | 0 |

| Standard starts since the last Premium completion | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 586 | 199 | 198 | **1** |
| 1 | 212 | 86 | 86 | 0 |
| 2 | 100 | 31 | 31 | 0 |
| 3 | 63 | 16 | 16 | 0 |
| 4 | 28 | 13 | 13 | 0 |
| 5 | 30 | 6 | 6 | 0 |
| 6 | 14 | 4 | 4 | 0 |
| 7 | 6 | 3 | 3 | 0 |
| 8 | 5 | 1 | 1 | 0 |
| 9 | 2 | 1 | 1 | 0 |
| 10 or more | 4 | 2 | 2 | 0 |

| Standard starts since the last Standard completion | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 778 | 250 | 249 | **1** |
| 1 | 214 | 91 | 91 | 0 |
| 2 | 58 | 21 | 21 | 0 |

| Standard starts since the last Premium hang-up | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 49 | 28 | 28 | 0 |
| 1 | 39 | 16 | 16 | 0 |
| 2 | 35 | 12 | 12 | 0 |
| 3 | 24 | 10 | 10 | 0 |
| 4 | 26 | 10 | 10 | 0 |
| 5 | 18 | 6 | 6 | 0 |
| 6 | 14 | 5 | 5 | 0 |
| 7 | 12 | 5 | 5 | 0 |
| 8 | 17 | 5 | 5 | 0 |
| 9 | 19 | 7 | 7 | 0 |
| 10 or more | 797 | 258 | 257 | **1** |

| Standard starts since the last Standard hang-up | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 237 | 132 | 132 | 0 |
| 1 | 143 | 81 | 81 | 0 |
| 2 | 142 | 60 | 60 | 0 |
| 3 | 103 | 45 | 44 | **1** |
| 4 | 84 | 21 | 21 | 0 |
| 5 | 40 | 13 | 13 | 0 |
| 6 | 48 | 6 | 6 | 0 |
| 7 | 20 | 3 | 3 | 0 |
| 8 | 22 | 1 | 1 | 0 |
| 9 | 15 | 0 | 0 | 0 |
| 10 or more | 196 | 0 | 0 | 0 |

| Premium completions since the last Premium arrival | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 457 | 140 | 140 | 0 |
| 1 | 442 | 153 | 152 | **1** |
| 2 | 120 | 54 | 54 | 0 |
| 3 | 30 | 15 | 15 | 0 |
| 4 | 1 | 0 | 0 | 0 |

| Premium completions since the last Standard arrival | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 446 | 135 | 135 | 0 |
| 1 | 489 | 171 | 171 | 0 |
| 2 | 98 | 42 | 42 | 0 |
| 3 | 17 | 14 | 13 | **1** |

| Premium completions since the last Premium start | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 321 | 88 | 88 | 0 |
| 1 | 445 | 142 | 141 | **1** |
| 2 | 216 | 100 | 100 | 0 |
| 3 | 68 | 32 | 32 | 0 |

| Premium completions since the last Standard start | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 464 | 163 | 163 | 0 |
| 1 | 411 | 144 | 144 | 0 |
| 2 | 115 | 37 | 36 | **1** |
| 3 | 37 | 10 | 10 | 0 |
| 4 | 15 | 7 | 7 | 0 |
| 5 | 4 | 0 | 0 | 0 |
| 6 | 2 | 0 | 0 | 0 |
| 7 | 1 | 0 | 0 | 0 |
| 8 | 1 | 1 | 1 | 0 |

| Premium completions since the last Standard completion | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 581 | 190 | 190 | 0 |
| 1 | 262 | 84 | 84 | 0 |
| 2 | 119 | 49 | 48 | **1** |
| 3 | 54 | 26 | 26 | 0 |
| 4 | 21 | 7 | 7 | 0 |
| 5 | 7 | 3 | 3 | 0 |
| 6 | 2 | 1 | 1 | 0 |
| 7 | 1 | 1 | 1 | 0 |
| 8 | 1 | 0 | 0 | 0 |
| 9 | 1 | 1 | 1 | 0 |
| 10 or more | 1 | 0 | 0 | 0 |

| Premium completions since the last Premium hang-up | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 35 | 19 | 19 | 0 |
| 1 | 45 | 24 | 24 | 0 |
| 2 | 37 | 12 | 12 | 0 |
| 3 | 26 | 11 | 11 | 0 |
| 4 | 24 | 7 | 7 | 0 |
| 5 | 31 | 8 | 8 | 0 |
| 6 | 20 | 5 | 5 | 0 |
| 7 | 21 | 10 | 10 | 0 |
| 8 | 25 | 9 | 9 | 0 |
| 9 | 17 | 7 | 7 | 0 |
| 10 or more | 769 | 250 | 249 | **1** |

| Premium completions since the last Standard hang-up | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 154 | 89 | 89 | 0 |
| 1 | 210 | 106 | 106 | 0 |
| 2 | 162 | 66 | 66 | 0 |
| 3 | 113 | 54 | 54 | 0 |
| 4 | 68 | 20 | 20 | 0 |
| 5 | 63 | 14 | 14 | 0 |
| 6 | 48 | 5 | 5 | 0 |
| 7 | 32 | 5 | 4 | **1** |
| 8 | 36 | 3 | 3 | 0 |
| 9 | 18 | 0 | 0 | 0 |
| 10 or more | 146 | 0 | 0 | 0 |

| Standard completions since the last Premium arrival | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 343 | 120 | 119 | **1** |
| 1 | 506 | 153 | 153 | 0 |
| 2 | 133 | 57 | 57 | 0 |
| 3 | 52 | 26 | 26 | 0 |
| 4 | 13 | 6 | 6 | 0 |
| 5 | 1 | 0 | 0 | 0 |
| 6 | 2 | 0 | 0 | 0 |

| Standard completions since the last Standard arrival | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 345 | 119 | 119 | 0 |
| 1 | 522 | 158 | 158 | 0 |
| 2 | 138 | 58 | 58 | 0 |
| 3 | 38 | 21 | 20 | **1** |
| 4 | 7 | 6 | 6 | 0 |

| Standard completions since the last Premium start | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 339 | 121 | 120 | **1** |
| 1 | 439 | 136 | 136 | 0 |
| 2 | 143 | 54 | 54 | 0 |
| 3 | 58 | 20 | 20 | 0 |
| 4 | 31 | 15 | 15 | 0 |
| 5 | 15 | 8 | 8 | 0 |
| 6 | 12 | 3 | 3 | 0 |
| 7 | 5 | 2 | 2 | 0 |
| 8 | 4 | 1 | 1 | 0 |
| 9 | 2 | 1 | 1 | 0 |
| 10 or more | 2 | 1 | 1 | 0 |

| Standard completions since the last Standard start | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 272 | 112 | 112 | 0 |
| 1 | 506 | 170 | 170 | 0 |
| 2 | 218 | 55 | 55 | 0 |
| 3 | 54 | 25 | 24 | **1** |

| Standard completions since the last Premium completion | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 469 | 172 | 171 | **1** |
| 1 | 254 | 81 | 81 | 0 |
| 2 | 131 | 43 | 43 | 0 |
| 3 | 83 | 26 | 26 | 0 |
| 4 | 50 | 19 | 19 | 0 |
| 5 | 26 | 9 | 9 | 0 |
| 6 | 18 | 5 | 5 | 0 |
| 7 | 10 | 4 | 4 | 0 |
| 8 | 3 | 1 | 1 | 0 |
| 9 | 4 | 1 | 1 | 0 |
| 10 or more | 2 | 1 | 1 | 0 |

| Standard completions since the last Premium hang-up | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 17 | 8 | 8 | 0 |
| 1 | 49 | 26 | 26 | 0 |
| 2 | 32 | 13 | 13 | 0 |
| 3 | 33 | 10 | 10 | 0 |
| 4 | 26 | 12 | 12 | 0 |
| 5 | 19 | 9 | 9 | 0 |
| 6 | 21 | 5 | 5 | 0 |
| 7 | 17 | 8 | 8 | 0 |
| 8 | 16 | 6 | 6 | 0 |
| 9 | 17 | 6 | 6 | 0 |
| 10 or more | 803 | 259 | 258 | **1** |

| Standard completions since the last Standard hang-up | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 117 | 69 | 69 | 0 |
| 1 | 207 | 115 | 115 | 0 |
| 2 | 146 | 72 | 72 | 0 |
| 3 | 111 | 39 | 39 | 0 |
| 4 | 74 | 32 | 32 | 0 |
| 5 | 72 | 21 | 21 | 0 |
| 6 | 43 | 9 | 8 | **1** |
| 7 | 37 | 4 | 4 | 0 |
| 8 | 28 | 0 | 0 | 0 |
| 9 | 15 | 0 | 0 | 0 |
| 10 or more | 200 | 1 | 1 | 0 |

| Premium hang-ups since the last Premium arrival | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 996 | 331 | 330 | **1** |
| 1 | 48 | 26 | 26 | 0 |
| 2 | 6 | 5 | 5 | 0 |

| Premium hang-ups since the last Standard arrival | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 1015 | 342 | 341 | **1** |
| 1 | 33 | 18 | 18 | 0 |
| 2 | 2 | 2 | 2 | 0 |

| Premium hang-ups since the last Premium start | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 994 | 330 | 329 | **1** |
| 1 | 49 | 27 | 27 | 0 |
| 2 | 7 | 5 | 5 | 0 |

| Premium hang-ups since the last Standard start | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 1001 | 334 | 333 | **1** |
| 1 | 48 | 27 | 27 | 0 |
| 2 | 1 | 1 | 1 | 0 |

| Premium hang-ups since the last Premium completion | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 1015 | 343 | 342 | **1** |
| 1 | 35 | 19 | 19 | 0 |

| Premium hang-ups since the last Standard completion | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 1033 | 354 | 353 | **1** |
| 1 | 16 | 7 | 7 | 0 |
| 2 | 1 | 1 | 1 | 0 |

| Premium hang-ups since the last Standard hang-up | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 946 | 321 | 320 | **1** |
| 1 | 79 | 31 | 31 | 0 |
| 2 | 25 | 10 | 10 | 0 |

| Standard hang-ups since the last Premium arrival | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 875 | 260 | 259 | **1** |
| 1 | 134 | 75 | 75 | 0 |
| 2 | 36 | 25 | 25 | 0 |
| 3 | 5 | 2 | 2 | 0 |

| Standard hang-ups since the last Standard arrival | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 876 | 247 | 246 | **1** |
| 1 | 146 | 94 | 94 | 0 |
| 2 | 26 | 19 | 19 | 0 |
| 3 | 2 | 2 | 2 | 0 |

| Standard hang-ups since the last Premium start | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 744 | 183 | 182 | **1** |
| 1 | 208 | 114 | 114 | 0 |
| 2 | 57 | 38 | 38 | 0 |
| 3 | 22 | 16 | 16 | 0 |
| 4 | 10 | 6 | 6 | 0 |
| 5 | 9 | 5 | 5 | 0 |

| Standard hang-ups since the last Standard start | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 813 | 230 | 229 | **1** |
| 1 | 199 | 103 | 103 | 0 |
| 2 | 32 | 25 | 25 | 0 |
| 3 | 6 | 4 | 4 | 0 |

| Standard hang-ups since the last Premium completion | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 896 | 273 | 272 | **1** |
| 1 | 98 | 52 | 52 | 0 |
| 2 | 37 | 27 | 27 | 0 |
| 3 | 11 | 7 | 7 | 0 |
| 4 | 5 | 2 | 2 | 0 |
| 5 | 3 | 1 | 1 | 0 |

| Standard hang-ups since the last Standard completion | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 933 | 293 | 292 | **1** |
| 1 | 93 | 54 | 54 | 0 |
| 2 | 11 | 7 | 7 | 0 |
| 3 | 11 | 6 | 6 | 0 |
| 4 | 2 | 2 | 2 | 0 |

| Standard hang-ups since the last Premium hang-up | Decisions | Real takes Standard | Model takes Standard | Mismatches |
|---|---|---|---|---|
| 0 | 150 | 41 | 41 | 0 |
| 1 | 134 | 40 | 40 | 0 |
| 2 | 93 | 34 | 34 | 0 |
| 3 | 89 | 36 | 36 | 0 |
| 4 | 104 | 38 | 37 | **1** |
| 5 | 73 | 24 | 24 | 0 |
| 6 | 66 | 14 | 14 | 0 |
| 7 | 51 | 24 | 24 | 0 |
| 8 | 31 | 10 | 10 | 0 |
| 9 | 48 | 22 | 22 | 0 |
| 10 or more | 211 | 79 | 79 | 0 |

**C2 by two quantities.** Of all pairs of these quantities, longest Standard wait (min) and Premium starts since the last Standard hang-up together predict the real choices best (95.4% on days not used to fit the cells). Each cell: real Standard / decisions, and model Standard if different.

| longest Standard wait (min) \ Premium starts since the last Standard hang-up | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 or more |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.0–0.5 | 0/20 | 0/12 | 0/14 | 0/12 | 0/10 | 0/12 | 0/3 | 0/3 | 0/1 | 0/3 | 0/25 |
| 0.5–1.0 | 0/27 | 0/26 | 0/16 | 0/12 | 0/9 | 0/4 | 0/5 | 0/2 | 0/5 | 0/6 | 0/25 |
| 1.0–1.5 | 0/34 | 0/20 | 0/20 | 0/25 | 0/16 | 0/12 | 0/6 | 0/2 | 0/6 | 0/6 | 0/36 |
| 1.5–2.0 | 0/46 | 0/22 | 0/21 | 0/14 | 0/9 | 0/6 | 0/10 | 0/4 | 0/4 | 0/2 | 0/17 |
| 2.0–2.5 | 45/45 | 34/35 | 17/17 | 11/12 | 5/6 | 6/10 | 0/4 | 1/5 |  | 0/3 | 0/11 |
| 2.5–3.0 | 51/51 | 23/23 | 11/12 | 12/14 | 3/5 | 5/6 | 0/2 | 1/4 | 0/1 |  | 0/15 |
| 3.0–3.5 | 28/28 | 12/13 | 5/6 | 7/7 | 4/6 | 4/4 | 0/3 | 0/1 | 0/1 | 0/2 | 0/7 |
| 3.5–4.0 | 22/22 | 3/3 | 3/5 | 2/2 | 2/4 | 2/5 |  | 0/3 |  | 0/1 | 0/5 |
| 4.0–4.5 | 19/19 | 2/2 | 1/1 | 2/3 | 2/2 | 1/3 |  |  | 0/1 | 0/1 | 0/2 |
| 4.5–5.0 | 9/9 | 1/1 |  |  |  |  |  |  | 0/1 |  |  |
| 5.0–5.5 | 4/4 |  |  |  |  |  |  |  |  | 1/1 (model **0**) |  |
| 6.0–6.5 | 1/1 |  |  |  |  |  |  |  |  |  |  |

**Example mismatches** (time in minutes from the period start; ids as in events.csv; waits in minutes at that instant)

| Component | Day | Period | Time | Premium waiting (longest wait) | Standard waiting (longest wait) | What differed |
|---|---|---|---|---|---|---|
| C2 type choice | 7 | 3 | 23.084 | 5 (3.71) | 3 (5.31) | real: agent 1 starts Standard customer 24; model: agent 1 starts Premium customer 29 |

### Part 2. Input models: subtrace-conditional

Test: univariate W1. Data: days 1–15, 240 periods. Runs per period and configuration: 50. p-values: calibrated null from 20 refits of fit.py; Holm-adjusted across the tested configurations for each output. Patience is always simulated by the model.

W measures how far the PIT values are from uniform. Compare it with "95% if correct", the value W stays below 95% of the time when the model is right.

| Configuration | Output | W | 95% if correct | p-value (Holm) | Mean PIT |
|---|---|---|---|---|---|
| all simulated | y1 | 0.028 | 0.045 | 0.235 | 0.53 |
| all simulated | y2 | 0.034 | 0.044 | 0.460 | 0.47 |
| all simulated | y3 | 0.064 | 0.036 | 0.008 | 0.44 |
| all simulated | y4 | 0.048 | 0.039 | 0.021 | 0.55 |
| Premium arrivals sim, Standard arrivals sim, service hist | y1 | 0.053 | 0.039 | 0.020 | 0.55 |
| Premium arrivals sim, Standard arrivals sim, service hist | y2 | 0.034 | 0.041 | 0.460 | 0.47 |
| Premium arrivals sim, Standard arrivals sim, service hist | y3 | 0.096 | 0.041 | 0.008 | 0.40 |
| Premium arrivals sim, Standard arrivals sim, service hist | y4 | 0.078 | 0.037 | 0.008 | 0.58 |
| Premium arrivals sim, Standard arrivals hist, service sim | y1 | 0.048 | 0.040 | 0.026 | 0.55 |
| Premium arrivals sim, Standard arrivals hist, service sim | y2 | 0.037 | 0.039 | 0.390 | 0.47 |
| Premium arrivals sim, Standard arrivals hist, service sim | y3 | 0.072 | 0.038 | 0.008 | 0.43 |
| Premium arrivals sim, Standard arrivals hist, service sim | y4 | 0.059 | 0.038 | 0.010 | 0.56 |
| Premium arrivals sim, Standard arrivals hist, service hist | y1 | 0.056 | 0.039 | 0.014 | 0.56 |
| Premium arrivals sim, Standard arrivals hist, service hist | y2 | 0.051 | 0.040 | 0.077 | 0.45 |
| Premium arrivals sim, Standard arrivals hist, service hist | y3 | 0.084 | 0.037 | 0.008 | 0.42 |
| Premium arrivals sim, Standard arrivals hist, service hist | y4 | 0.072 | 0.042 | 0.008 | 0.57 |
| Premium arrivals hist, Standard arrivals sim, service sim | y1 | 0.060 | 0.038 | 0.015 | 0.56 |
| Premium arrivals hist, Standard arrivals sim, service sim | y2 | 0.027 | 0.038 | 0.460 | 0.47 |
| Premium arrivals hist, Standard arrivals sim, service sim | y3 | 0.091 | 0.039 | 0.008 | 0.41 |
| Premium arrivals hist, Standard arrivals sim, service sim | y4 | 0.061 | 0.042 | 0.010 | 0.56 |
| Premium arrivals hist, Standard arrivals sim, service hist | y1 | 0.066 | 0.043 | 0.014 | 0.57 |
| Premium arrivals hist, Standard arrivals sim, service hist | y2 | 0.028 | 0.039 | 0.460 | 0.47 |
| Premium arrivals hist, Standard arrivals sim, service hist | y3 | 0.071 | 0.039 | 0.008 | 0.43 |
| Premium arrivals hist, Standard arrivals sim, service hist | y4 | 0.072 | 0.039 | 0.010 | 0.57 |
| Premium arrivals hist, Standard arrivals hist, service sim | y1 | 0.055 | 0.038 | 0.020 | 0.56 |
| Premium arrivals hist, Standard arrivals hist, service sim | y2 | 0.048 | 0.041 | 0.168 | 0.45 |
| Premium arrivals hist, Standard arrivals hist, service sim | y3 | 0.106 | 0.037 | 0.008 | 0.39 |
| Premium arrivals hist, Standard arrivals hist, service sim | y4 | 0.069 | 0.042 | 0.010 | 0.57 |
| arrivals and service hist | y1 | 0.081 | 0.037 | 0.008 | 0.58 |
| arrivals and service hist | y2 | 0.064 | 0.044 | 0.016 | 0.44 |
| arrivals and service hist | y3 | 0.098 | 0.037 | 0.008 | 0.40 |
| arrivals and service hist | y4 | 0.099 | 0.041 | 0.008 | 0.60 |

Mean PIT: about 0.5 if the model is right; above 0.5, the model underpredicts that output; below 0.5, it overpredicts.

**Importance scores** (shares, sum to 1; read with the W values):

| Output | Premium arrivals | Standard arrivals | Service | Logic |
|---|---|---|---|---|
| y1 | 0.10 | 0.09 | 0.10 | 0.71 |
| y2 | 0.02 | 0.26 | 0.20 | 0.52 |
| y3 | 0.04 | 0.03 | 0.03 | 0.91 |
| y4 | 0.07 | 0.05 | 0.05 | 0.83 |
