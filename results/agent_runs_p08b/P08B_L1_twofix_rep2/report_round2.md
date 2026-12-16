## Validation results (round2)

Data: days 1–15.

Stages: stage 1 passes; stage 2 does not pass.

### Stage 1. Logic: step replay

Every instant with a real event was replayed: the simulator was started in the recorded state just before it, with the recorded inputs, and run to the next recorded event. Steps: 9972; steps with a mismatch: 0.

| Component | Checked | Mismatches |
|---|---|---|
| C1 start or wait | 4858 | 0 |
| C2 which caller | 4858 | 0 |
| C3 which server | 4858 | 0 |
| timing | 9972 (steps) | 0 |
| state bookkeeping | 9972 (steps) | 0 |

C1 counts decisions: a server free at the instant (after the completions at it) while one of the callers it can serve waits at its station, not taken by another server at that instant (callers arriving at the instant included). C2 and C3 count the real starts. Timing and bookkeeping are checked only in steps where every decision matched.


**Match rates** (stage 1 passes when every part matches in at least 95% of the cases checked and no step ends in an error): C1 start or wait 100.0%; C2 which caller 100.0%; C3 which server 100.0%; timing 100.0%; state bookkeeping 100.0%.

### Stage 2. Input models in the whole model: joint output test

Data: days 1–15 (240 periods); 100 runs of the model per period and configuration, each started from the recorded state at the start of the period. In a configuration, each input process is either recorded (fixed to the real values) or simulated (drawn from the fitted input model).

| Configuration | Simulated | Recorded | W | 95% bound | p (Holm) | Rejected | mean PIT y1 | y2 | y3 | y4 |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | arrivals (with the class), service | – | 0.2624 | 0.2335 | 0.030 | **yes** | 0.491 | 0.492 | 0.499 | 0.598 |
| 2 | arrivals (with the class) | service | 0.2486 | 0.2232 | 0.030 | **yes** | 0.496 | 0.504 | 0.500 | 0.589 |
| 3 | service | arrivals (with the class) | 0.2043 | 0.2169 | 0.812 | no | 0.503 | 0.510 | 0.486 | 0.489 |

**Importance shares** (how much of the distance W across configurations each part explains): arrivals (with the class) 96.8%; service 2.5%; the logic 0.7%.

**2 of 3 configurations rejected.** Stage 2 passes when no configuration is rejected.

