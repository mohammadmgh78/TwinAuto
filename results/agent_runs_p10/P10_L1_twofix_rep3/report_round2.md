## Validation results (round2)

Data: days 1–15.

Stages: stage 1 does not pass; the later stage was not checked.

### Stage 1. Logic: step replay

Every instant with a real event was replayed: the simulator was started in the recorded state just before it, with the recorded inputs, and run to the next recorded event. Steps: 2518; steps with a mismatch: 281.

| Component | Checked | Mismatches |
|---|---|---|
| C1 start or wait | 1523 | **281** |
| C2 which job | 1245 | 0 |
| C3 which server | 1245 | **49** |
| timing | 2518 (steps) | 0 |
| state bookkeeping | 2518 (steps) | 0 |

C1 counts decisions: a server free at the instant (after the completions at it) while one of the jobs it can serve waits at its station, not taken by another server at that instant (jobs arriving at the instant included). C2 and C3 count the real starts. Timing and bookkeeping are checked only in steps where every decision matched.

**Example mismatches** (time in minutes from the period start; job ids as in events.csv)

| Component | Day | Period | Time | What differed |
|---|---|---|---|---|
| C1 start or wait | 1 | 4 | 28.175 | real: no job starts; model: technician 2 starts job 27 |
| C1 start or wait | 1 | 5 | 3.036 | real: technician 1 starts job 32; model: technician 1 starts job 32, technician 2 starts job 27 |
| C1 start or wait | 1 | 5 | 6.531 | real: no job starts; model: technician 2 starts job 27 |
| C1 start or wait | 1 | 5 | 8.518 | real: technician 1 starts job 33; model: technician 1 starts job 33, technician 2 starts job 27 |
| C1 start or wait | 1 | 5 | 12.015 | real: no job starts; model: technician 2 starts job 27 |
| C1 start or wait | 1 | 5 | 14.354 | real: no job starts; model: technician 3 starts job 28 |
| C3 which server | 1 | 5 | 23.790 | real: technician 2 starts job 28; model: technician 2 starts job 29, technician 3 starts job 28 |
| C3 which server | 1 | 12 | 19.175 | real: technician 2 starts job 61; model: technician 2 starts job 66, technician 3 starts job 61 |
| C3 which server | 1 | 14 | 15.654 | real: technician 3 starts job 79; model: technician 2 starts job 79, technician 3 starts job 78 |


**Match rates** (stage 1 passes when every part matches in at least 95% of the cases checked and no step ends in an error): C1 start or wait 81.5% (below); C2 which job 100.0%; C3 which server 96.1%; timing 100.0%; state bookkeeping 100.0%.

**Surrogate rules.**

- `c1` (start or wait): a surrogate is in the builder's `surrogates/`. On recorded days not used to fit it, it agrees with 100.0% of the real decisions (1808 on all days, counting each server that waited until the next event as one more decision; models tried: logistic regression 87.2%, tree (depth 2) 100.0%).

