## Validation results (round1)

Data: days 1–15.

### Part 1. Logic: step replay

Every instant with a real event was replayed: the simulator was started in the recorded state just before it, with the recorded inputs, and run to the next recorded event. Steps: 9052; steps with a mismatch: 2650.

| Component | Decisions checked | Mismatches |
|---|---|---|
| L1 admission | 4586 | 0 |
| L2 queue discipline | 2494 | **120** |
| L3 Server 1 | 4253 | 0 |
| L4 Server 2 | 6425 | **729** |
| timing | 9052 (steps checked) | 0 |
| state bookkeeping | 9052 (steps checked) | 0 |
| error | 9052 (steps checked) | **1801** |

Timing and state bookkeeping are checked only in steps where every decision matched. Queue discipline (L2) is checked whenever both the real and the simulated server started someone.

**L1 admission, by number in system before the arrival**

| In system | Decisions | Real admits | Model admits | Mismatches |
|---|---|---|---|---|
| 0 | 851 | 851 | 851 | 0 |
| 1 | 885 | 885 | 885 | 0 |
| 2 | 851 | 851 | 851 | 0 |
| 3 | 746 | 746 | 746 | 0 |
| 4 | 470 | 470 | 470 | 0 |
| 5 | 297 | 297 | 297 | 0 |
| 6 | 210 | 210 | 210 | 0 |
| 7 | 162 | 162 | 162 | 0 |
| 8 | 114 | 0 | 0 | 0 |

**L3 Server 1, by number waiting when it decided (Server 1 idle)**

| Waiting | Decisions | Real starts | Model starts | Mismatches |
|---|---|---|---|---|
| 0 | 853 | 0 | 0 | 0 |
| 1 | 1759 | 1759 | 1377 | 0 |
| 2 | 1056 | 1056 | 630 | 0 |
| 3 | 248 | 248 | 158 | 0 |
| 4 | 144 | 144 | 93 | 0 |
| 5 | 112 | 112 | 62 | 0 |
| 6 | 81 | 81 | 54 | 0 |

**L4 Server 2, by number waiting when it decided (Server 2 idle)**

| Waiting | Decisions | Real starts | Model starts | Mismatches |
|---|---|---|---|---|
| 0 | 2574 | 0 | 0 | 0 |
| 1 | 1665 | 0 | 0 | 0 |
| 2 | 1115 | 0 | 0 | 0 |
| 3 | 739 | 739 | 0 | **645** |
| 4 | 153 | 153 | 0 | **84** |
| 5 | 98 | 98 | 69 | 0 |
| 6 | 81 | 81 | 51 | 0 |

**Example mismatches** (day, period, time in minutes from the period start; ids as in events.csv)

| Component | Day | Period | Time | In system before | Waiting before | What differed |
|---|---|---|---|---|---|---|
| L2 queue discipline | 1 | 4 | 5.385 | 7 | 5 | Server 2: real starts customer 3, model starts customer 7 |
| L2 queue discipline | 1 | 11 | 5.378 | 7 | 5 | Server 2: real starts customer 2, model starts customer 6 |
| L2 queue discipline | 1 | 11 | 6.193 | 8 | 6 | Server 2: real starts customer 3, model starts customer 9 |
| L4 Server 2 | 1 | 3 | 3.419 | 3 | 2 | Server 2: real starts customer 2, model stays idle |
| L4 Server 2 | 1 | 3 | 6.785 | 5 | 3 | Server 2: real starts customer 8, model stays idle |
| L4 Server 2 | 1 | 3 | 8.201 | 3 | 2 | Server 2: real starts customer 9, model stays idle |
| error | 1 | 0 | 2.321 | 1 | 0 | ValueError: total service smaller than elapsed service |
| error | 1 | 0 | 7.453 | 1 | 0 | ValueError: total service smaller than elapsed service |
| error | 1 | 0 | 9.932 | 1 | 0 | ValueError: total service smaller than elapsed service |

### Part 2. Input models: subtrace-conditional

Test: univariate W1. Data: days 1–15, 240 periods. Runs per period and configuration: 50. p-values: calibrated null from 20 refits of fit.py; Holm-adjusted across the tested configurations for each output. Full replay (both inputs historical) is not tested.

W measures how far the PIT values are from uniform. Compare it with "95% if correct", the value W stays below 95% of the time when the model is right.

| Configuration | Output | W | 95% if correct | p-value (Holm) | Mean PIT |
|---|---|---|---|---|---|
| all simulated | y1 | 0.192 | 0.041 | 0.003 | 0.31 |
| all simulated | y2 | 0.158 | 0.044 | 0.003 | 0.66 |
| arrivals sim, service hist | y1 | 0.264 | 0.044 | 0.003 | 0.24 |
| arrivals sim, service hist | y2 | 0.183 | 0.043 | 0.003 | 0.68 |
| arrivals hist, service sim | y1 | 0.208 | 0.056 | 0.003 | 0.29 |
| arrivals hist, service sim | y2 | 0.229 | 0.043 | 0.003 | 0.73 |

Mean PIT: about 0.5 if the model is right; above 0.5, the model underpredicts that output; below 0.5, it overpredicts.

**Importance scores** (shares, sum to 1; read with the W values):

| Output | Arrivals | Service | Logic |
|---|---|---|---|
| y1 | 0.00 | 0.07 | 0.93 |
| y2 | 0.10 | 0.02 | 0.88 |
