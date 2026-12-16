## Validation results (round2)

Data: days 1–15.

### Part 1. Logic: step replay

Every instant with a real event was replayed: the simulator was started in the recorded state just before it, with the recorded inputs, and run to the next recorded event. Steps: 9052; steps with a mismatch: 0.

| Component | Decisions checked | Mismatches |
|---|---|---|
| L1 admission | 4586 | 0 |
| L2 queue discipline | 4471 | 0 |
| L3 Server 1 | 4253 | 0 |
| L4 Server 2 | 6425 | 0 |
| timing | 9052 (steps checked) | 0 |
| state bookkeeping | 9052 (steps checked) | 0 |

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
| 1 | 1759 | 1759 | 1759 | 0 |
| 2 | 1056 | 1056 | 1056 | 0 |
| 3 | 248 | 248 | 248 | 0 |
| 4 | 144 | 144 | 144 | 0 |
| 5 | 112 | 112 | 112 | 0 |
| 6 | 81 | 81 | 81 | 0 |

**L4 Server 2, by number waiting when it decided (Server 2 idle)**

| Waiting | Decisions | Real starts | Model starts | Mismatches |
|---|---|---|---|---|
| 0 | 2574 | 0 | 0 | 0 |
| 1 | 1665 | 0 | 0 | 0 |
| 2 | 1115 | 0 | 0 | 0 |
| 3 | 739 | 739 | 739 | 0 |
| 4 | 153 | 153 | 153 | 0 |
| 5 | 98 | 98 | 98 | 0 |
| 6 | 81 | 81 | 81 | 0 |

### Part 2. Input models: subtrace-conditional

Test: univariate W1. Data: days 1–15, 240 periods. Runs per period and configuration: 50. p-values: calibrated null from 20 refits of fit.py; Holm-adjusted across the tested configurations for each output. Full replay (both inputs historical) is not tested.

W measures how far the PIT values are from uniform. Compare it with "95% if correct", the value W stays below 95% of the time when the model is right.

| Configuration | Output | W | 95% if correct | p-value (Holm) | Mean PIT |
|---|---|---|---|---|---|
| all simulated | y1 | 0.015 | 0.050 | 1.000 | 0.49 |
| all simulated | y2 | 0.019 | 0.047 | 1.000 | 0.48 |
| arrivals sim, service hist | y1 | 0.030 | 0.044 | 0.674 | 0.48 |
| arrivals sim, service hist | y2 | 0.016 | 0.049 | 1.000 | 0.49 |
| arrivals hist, service sim | y1 | 0.012 | 0.052 | 1.000 | 0.51 |
| arrivals hist, service sim | y2 | 0.017 | 0.045 | 1.000 | 0.48 |

Mean PIT: about 0.5 if the model is right; above 0.5, the model underpredicts that output; below 0.5, it overpredicts.

**Importance scores** (shares, sum to 1; read with the W values):

| Output | Arrivals | Service | Logic |
|---|---|---|---|
| y1 | 0.01 | 0.25 | 0.74 |
| y2 | 0.01 | 0.04 | 0.95 |
