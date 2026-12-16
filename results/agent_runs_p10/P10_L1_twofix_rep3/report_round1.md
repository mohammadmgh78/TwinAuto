## Validation results (round1)

Data: days 1–15.

Stages: stage 1 does not pass; the later stage was not checked.

### Stage 1. Logic: step replay

Every instant with a real event was replayed: the simulator was started in the recorded state just before it, with the recorded inputs, and run to the next recorded event. Steps: 2518; steps with a mismatch: 1352.

| Component | Checked | Mismatches |
|---|---|---|
| C1 start or wait | 1523 | **132** |
| C2 which job | 1245 | 0 |
| C3 which server | 1245 | **5** |
| timing | 2518 (steps) | 0 |
| state bookkeeping | 2518 (steps) | **1220** |

C1 counts decisions: a server free at the instant (after the completions at it) while one of the jobs it can serve waits at its station, not taken by another server at that instant (jobs arriving at the instant included). C2 and C3 count the real starts. Timing and bookkeeping are checked only in steps where every decision matched.

**Example mismatches** (time in minutes from the period start; job ids as in events.csv)

| Component | Day | Period | Time | What differed |
|---|---|---|---|---|
| C1 start or wait | 1 | 5 | 6.531 | real: no job starts; model: technician 2 starts job 27 |
| C1 start or wait | 1 | 5 | 12.015 | real: no job starts; model: technician 2 starts job 27 |
| C1 start or wait | 1 | 5 | 23.022 | real: no job starts; model: technician 3 starts job 28 |
| C1 start or wait | 1 | 5 | 29.008 | real: no job starts; model: technician 3 starts job 29 |
| C1 start or wait | 1 | 12 | 5.226 | real: no job starts; model: technician 2 starts job 59 |
| C1 start or wait | 1 | 12 | 5.255 | real: technician 1 starts job 67; model: technician 1 starts job 67, technician 2 starts job 59 |
| C3 which server | 4 | 5 | 3.865 | real: technician 3 starts job 24; model: technician 2 starts job 24, technician 3 starts job 26 |
| C3 which server | 4 | 12 | 6.922 | real: technician 1 starts job 80; model: technician 1 starts job 81, technician 2 starts job 80 |
| C3 which server | 4 | 12 | 17.535 | real: technician 2 starts job 81; model: technician 1 starts job 81, technician 2 starts job 69, technician 3 starts job 70 |
| state bookkeeping | 1 | 0 | 5.650 | state at 5.650: model starts job 1, which is not waiting in the real state |
| state bookkeeping | 1 | 0 | 18.845 | state at 18.845: model starts job 2, which is not waiting in the real state |
| state bookkeeping | 1 | 1 | 7.888 | state at 7.888: model starts job 5, which is not waiting in the real state |


**Match rates** (stage 1 passes when every part matches in at least 95% of the cases checked and no step ends in an error): C1 start or wait 91.3% (below); C2 which job 100.0%; C3 which server 99.6%; timing 100.0%; state bookkeeping 51.5% (below).

**No surrogate in this round.** state bookkeeping is below 95% or in error. A wrong state makes the decisions that follow it look wrong, so the state is corrected first; surrogates for decisions still below the threshold are fitted once it passes.

