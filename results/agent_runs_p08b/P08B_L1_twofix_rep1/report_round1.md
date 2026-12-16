## Validation results (round1)

Data: days 1–15.

Stages: stage 1 does not pass; the later stage was not checked.

### Stage 1. Logic: step replay

Every instant with a real event was replayed: the simulator was started in the recorded state just before it, with the recorded inputs, and run to the next recorded event. Steps: 9972; steps with a mismatch: 4843.

| Component | Checked | Mismatches |
|---|---|---|
| C1 start or wait | 4858 | 0 |
| C2 which caller | 4858 | 0 |
| C3 which server | 4858 | 0 |
| timing | 9972 (steps) | 0 |
| state bookkeeping | 9972 (steps) | **4843** |

C1 counts decisions: a server free at the instant (after the completions at it) while one of the callers it can serve waits at its station, not taken by another server at that instant (callers arriving at the instant included). C2 and C3 count the real starts. Timing and bookkeeping are checked only in steps where every decision matched.

**Example mismatches** (time in minutes from the period start; caller ids as in events.csv)

| Component | Day | Period | Time | What differed |
|---|---|---|---|---|
| state bookkeeping | 1 | 0 | 5.953 | state at 8.562: real ({'queue': []}, [None, None, None]), model ({'queue': []}, [1, None, None]) |
| state bookkeeping | 1 | 0 | 11.469 | state at 12.238: real ({'queue': []}, [None, 3, None]), model ({'queue': []}, [2, 3, None]) |
| state bookkeeping | 1 | 0 | 12.238 | state at 15.172: real ({'queue': []}, [None, None, None]), model ({'queue': []}, [None, 3, None]) |


**Match rates** (stage 1 passes when every part matches in at least 95% of the cases checked and no step ends in an error): C1 start or wait 100.0%; C2 which caller 100.0%; C3 which server 100.0%; timing 100.0%; state bookkeeping 51.4% (below).

