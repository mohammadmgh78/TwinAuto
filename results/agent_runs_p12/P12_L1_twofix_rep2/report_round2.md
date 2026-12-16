## Validation results (round2)

Data: days 1–15.

Stages: stage 1 passes; stage 2 does not pass.

### Stage 1. Logic: step replay

Every instant with a real event was replayed: the simulator was started in the recorded state just before it, with the recorded inputs, and run to the next recorded event. Steps: 5464; steps with a mismatch: 0.

| Component | Checked | Mismatches |
|---|---|---|
| C1 start or wait | 6772 | 0 |
| C2 which order | 3143 | 0 |
| C3 which server | 3143 | 0 |
| timing | 5464 (steps) | 0 |
| state bookkeeping | 5464 (steps) | 0 |

C1 counts decisions: a server free at the instant (after the completions at it) while one of the orders it can serve waits at its station, not taken by another server at that instant (orders arriving at the instant included). C2 and C3 count the real starts. Timing and bookkeeping are checked only in steps where every decision matched.


**Match rates** (stage 1 passes when every part matches in at least 95% of the cases checked and no step ends in an error): C1 start or wait 100.0%; C2 which order 100.0%; C3 which server 100.0%; timing 100.0%; state bookkeeping 100.0%.

### Stage 2. Input models in the whole model: joint output test

Data: days 1–15 (240 periods); 100 runs of the model per period and configuration, each started from the recorded state at the start of the period. In a configuration, each input process is either recorded (fixed to the real values) or simulated (drawn from the fitted input model).

| Configuration | Simulated | Recorded | W | 95% bound | p (Holm) | Rejected | mean PIT y1 | y2 | y3 | y4 |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | arrivals (with the order sizes), picking, packing | – | 0.2310 | 0.2223 | 0.018 | **yes** | 0.476 | 0.488 | 0.481 | 0.489 |
| 2 | arrivals (with the order sizes), picking | packing | 0.2117 | 0.2204 | 1.000 | no | 0.478 | 0.512 | 0.501 | 0.502 |
| 3 | arrivals (with the order sizes), packing | picking | 0.2351 | 0.2189 | 0.018 | **yes** | 0.459 | 0.489 | 0.475 | 0.493 |
| 4 | arrivals (with the order sizes) | picking, packing | 0.2095 | 0.2206 | 1.000 | no | 0.467 | 0.487 | 0.523 | 0.496 |
| 5 | picking, packing | arrivals (with the order sizes) | 0.2345 | 0.2298 | 0.050 | no | 0.481 | 0.504 | 0.511 | 0.476 |
| 6 | picking | arrivals (with the order sizes), packing | 0.2230 | 0.2310 | 1.000 | no | 0.514 | 0.530 | 0.470 | 0.520 |
| 7 | packing | arrivals (with the order sizes), picking | 0.2351 | 0.2159 | 0.018 | **yes** | 0.499 | 0.511 | 0.520 | 0.499 |

**Importance shares** (how much of the distance W across configurations each part explains): packing 78.3%; arrivals (with the order sizes) 11.8%; picking 9.9%; the logic 0.0%.

**3 of 7 configurations rejected.** Stage 2 passes when no configuration is rejected.

