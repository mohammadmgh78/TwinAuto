## Validation results (round1)

Data: days 1–15.

Stages: stage 1 does not pass; the later stage was not checked.

### Stage 1. Logic: step replay

Every instant with a real event was replayed: the simulator was started in the recorded state just before it, with the recorded inputs, and run to the next recorded event. Steps: 7872; steps with a mismatch: 1910.

| Component | Checked | Mismatches |
|---|---|---|
| C1 start or wait | 4986 | **110** |
| C2 which caller | 3944 | 0 |
| C3 which server | 3944 | 0 |
| timing | 7872 (steps) | 0 |
| state bookkeeping | 7872 (steps) | **1800** |

C1 counts decisions: a server free at the instant (after the completions at it) while one of the callers it can serve waits at its station, not taken by another server at that instant (callers arriving at the instant included). C2 and C3 count the real starts. Timing and bookkeeping are checked only in steps where every decision matched.

**Example mismatches** (time in minutes from the period start; caller ids as in events.csv)

| Component | Day | Period | Time | What differed |
|---|---|---|---|---|
| C1 start or wait | 1 | 4 | 3.933 | real: agent 3 starts caller 57; model: no caller starts |
| C1 start or wait | 1 | 4 | 8.410 | real: agent 3 starts caller 62; model: no caller starts |
| C1 start or wait | 1 | 5 | 27.266 | real: agent 3 starts caller 91; model: no caller starts |
| C1 start or wait | 1 | 6 | 8.716 | real: agent 3 starts caller 96; model: no caller starts |
| C1 start or wait | 1 | 6 | 15.826 | real: agent 3 starts caller 101; model: no caller starts |
| C1 start or wait | 1 | 6 | 24.599 | real: agent 3 starts caller 106; model: no caller starts |
| state bookkeeping | 1 | 0 | 14.139 | state at 17.786: caller 5 waiting in `queue`, time it joined `queue`: real 13.963, model 14.139 |
| state bookkeeping | 1 | 1 | 2.902 | state at 3.865: caller 11 waiting in `queue`, time it joined `queue`: real 2.192, model 2.902 |
| state bookkeeping | 1 | 1 | 4.850 | state at 5.328: caller 12 waiting in `queue`, time it joined `queue`: real 3.865, model 4.850 |


**Match rates** (stage 1 passes when every part matches in at least 95% of the cases checked and no step ends in an error): C1 start or wait 97.8%; C2 which caller 100.0%; C3 which server 100.0%; timing 100.0%; state bookkeeping 77.1% (below).

