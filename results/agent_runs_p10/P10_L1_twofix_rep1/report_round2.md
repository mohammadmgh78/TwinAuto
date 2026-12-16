## Validation results (round2)

Data: days 1–15.

Stages: stage 1 passes; stage 2 passes.

### Stage 1. Logic: step replay

Every instant with a real event was replayed: the simulator was started in the recorded state just before it, with the recorded inputs, and run to the next recorded event. Steps: 2518; steps with a mismatch: 0.

| Component | Checked | Mismatches |
|---|---|---|
| C1 start or wait | 1523 | 0 |
| C2 which job | 1245 | 0 |
| C3 which server | 1245 | 0 |
| timing | 2518 (steps) | 0 |
| state bookkeeping | 2518 (steps) | 0 |

C1 counts decisions: a server free at the instant (after the completions at it) while one of the jobs it can serve waits at its station, not taken by another server at that instant (jobs arriving at the instant included). C2 and C3 count the real starts. Timing and bookkeeping are checked only in steps where every decision matched.


**Match rates** (stage 1 passes when every part matches in at least 95% of the cases checked and no step ends in an error): C1 start or wait 100.0%; C2 which job 100.0%; C3 which server 100.0%; timing 100.0%; state bookkeeping 100.0%.

### Stage 2. Input models in the whole model: joint output test

Data: days 1–15 (240 periods); 100 runs of the model per period and configuration, each started from the recorded state at the start of the period. In a configuration, each input process is either recorded (fixed to the real values) or simulated (drawn from the fitted input model).

| Configuration | Simulated | Recorded | W | 95% bound | p (Holm) | Rejected | mean PIT y1 | y2 | y3 | y4 |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | arrivals (with the job types), service | – | 0.2284 | 0.2310 | 0.267 | no | 0.559 | 0.479 | 0.506 | 0.549 |
| 2 | arrivals (with the job types) | service | 0.2166 | 0.2195 | 0.297 | no | 0.537 | 0.554 | 0.505 | 0.530 |
| 3 | service | arrivals (with the job types) | 0.2273 | 0.2332 | 0.297 | no | 0.531 | 0.437 | 0.484 | 0.489 |

**Importance shares** (how much of the distance W across configurations each part explains): service 93.8%; arrivals (with the job types) 6.0%; the logic 0.2%.

**0 of 3 configurations rejected.** Stage 2 passes when no configuration is rejected.

