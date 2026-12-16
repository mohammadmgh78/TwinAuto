## Validation results (round2)

Data: days 1–15.

Stages: stage 1 passes; stage 2 passes.

### Stage 1. Logic: step replay

Every instant with a real event was replayed: the simulator was started in the recorded state just before it, with the recorded inputs, and run to the next recorded event. Steps: 2892; steps with a mismatch: 0.

| Component | Checked | Mismatches |
|---|---|---|
| C1 start or wait | 1934 | 0 |
| C2 which patient | 1934 | 0 |
| C3 which server | 1934 | 0 |
| timing | 2892 (steps) | 0 |
| state bookkeeping | 2892 (steps) | 0 |

C1 counts decisions: a server free at the instant (after the completions at it) while one of the patients it can serve waits at its station, not taken by another server at that instant (patients arriving at the instant included). C2 and C3 count the real starts. Timing and bookkeeping are checked only in steps where every decision matched.


**Match rates** (stage 1 passes when every part matches in at least 95% of the cases checked and no step ends in an error): C1 start or wait 100.0%; C2 which patient 100.0%; C3 which server 100.0%; timing 100.0%; state bookkeeping 100.0%.

### Stage 2. Input models in the whole model: joint output test

Data: days 1–15 (240 periods); 100 runs of the model per period and configuration, each started from the recorded state at the start of the period. In a configuration, each input process is either recorded (fixed to the real values) or simulated (drawn from the fitted input model).

| Configuration | Simulated | Recorded | W | 95% bound | p (Holm) | Rejected | mean PIT y1 | y2 | y3 | y4 |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | arrivals (with the urgency), service (triage and consultations) | – | 0.2201 | 0.2310 | 1.000 | no | 0.519 | 0.522 | 0.516 | 0.511 |
| 2 | arrivals (with the urgency) | service (triage and consultations) | 0.2052 | 0.2152 | 1.000 | no | 0.519 | 0.528 | 0.511 | 0.492 |
| 3 | service (triage and consultations) | arrivals (with the urgency) | 0.2403 | 0.2535 | 1.000 | no | 0.516 | 0.514 | 0.498 | 0.500 |

**Importance shares** (how much of the distance W across configurations each part explains): service (triage and consultations) 63.4%; the logic 22.2%; arrivals (with the urgency) 14.4%.

**0 of 3 configurations rejected.** Stage 2 passes when no configuration is rejected.

