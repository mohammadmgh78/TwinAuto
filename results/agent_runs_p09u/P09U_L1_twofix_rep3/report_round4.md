## Validation results (round4)

Data: days 1–15.

Stages: stage 1 passes; stage 2 passes.

### Stage 1. Logic: step replay

Every instant with a real event was replayed: the simulator was started in the recorded state just before it, with the recorded inputs, and run to the next recorded event. Steps: 7872; steps with a mismatch: 0.

| Component | Checked | Mismatches |
|---|---|---|
| C1 start or wait | 4986 | 0 |
| C2 which caller | 3944 | 0 |
| C3 which server | 3944 | 0 |
| timing | 7872 (steps) | 0 |
| state bookkeeping | 7872 (steps) | 0 |

C1 counts decisions: a server free at the instant (after the completions at it) while one of the callers it can serve waits at its station, not taken by another server at that instant (callers arriving at the instant included). C2 and C3 count the real starts. Timing and bookkeeping are checked only in steps where every decision matched.


**Match rates** (stage 1 passes when every part matches in at least 95% of the cases checked and no step ends in an error): C1 start or wait 100.0%; C2 which caller 100.0%; C3 which server 100.0%; timing 100.0%; state bookkeeping 100.0%.

### Stage 2. Input models in the whole model: joint output test

Data: days 1–15 (240 periods); 100 runs of the model per period and configuration, each started from the recorded state at the start of the period. In a configuration, each input process is either recorded (fixed to the real values) or simulated (drawn from the fitted input model).

| Configuration | Simulated | Recorded | W | 95% bound | p (Holm) | Rejected | mean PIT y1 | y2 | y3 | y4 |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | arrivals, service | – | 0.2747 | 0.2893 | 0.950 | no | 0.505 | 0.494 | 0.515 | 0.511 |
| 2 | arrivals | service | 0.2330 | 0.2614 | 0.990 | no | 0.505 | 0.481 | 0.512 | 0.504 |
| 3 | service | arrivals | 0.2512 | 0.2570 | 0.564 | no | 0.465 | 0.508 | 0.473 | 0.468 |

**Importance shares** (how much of the distance W across configurations each part explains): arrivals 42.2%; service 42.1%; the logic 15.7%.

**0 of 3 configurations rejected.** Stage 2 passes when no configuration is rejected.

