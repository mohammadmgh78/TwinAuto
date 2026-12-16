## Validation results (round3)

Data: days 1–15.

Stages: stage 1 passes; stage 2 passes.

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
| 1 | arrivals (with the class), service | – | 0.2138 | 0.2246 | 1.000 | no | 0.512 | 0.516 | 0.497 | 0.548 |
| 2 | arrivals (with the class) | service | 0.2087 | 0.2175 | 1.000 | no | 0.509 | 0.525 | 0.497 | 0.526 |
| 3 | service | arrivals (with the class) | 0.2043 | 0.2169 | 1.000 | no | 0.503 | 0.510 | 0.486 | 0.489 |

**Importance shares** (how much of the distance W across configurations each part explains): the logic 69.5%; service 29.4%; arrivals (with the class) 1.1%.

**0 of 3 configurations rejected.** Stage 2 passes when no configuration is rejected.

