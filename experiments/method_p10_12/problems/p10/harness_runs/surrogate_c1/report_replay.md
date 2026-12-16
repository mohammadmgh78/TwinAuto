## Validation results (surrogate_p10_c1)

Data: days 1–15.

### Part 1. Logic: step replay

Every instant with a real event was replayed: the simulator was started in the recorded state just before it, with the recorded inputs, and run to the next recorded event. Steps: 2518; steps with a mismatch: 0.

| Component | Checked | Mismatches |
|---|---|---|
| C1 start or wait | 1523 | 0 |
| C2 which job | 1245 | 0 |
| C3 which server | 1245 | 0 |
| timing | 2518 (steps) | 0 |
| state bookkeeping | 2518 (steps) | 0 |

C1 counts decisions: a server free at the instant (after the completions at it) while one of the jobs it can serve waits at its station, not taken by another server at that instant (jobs arriving at the instant included). C2 and C3 count the real starts. Timing and bookkeeping are checked only in steps where every decision matched.

