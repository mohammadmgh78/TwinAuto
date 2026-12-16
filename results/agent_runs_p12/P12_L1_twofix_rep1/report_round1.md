## Validation results (round1)

Data: days 1–15.

Stages: stage 1 does not pass; the later stage was not checked.

### Stage 1. Logic: step replay

Every instant with a real event was replayed: the simulator was started in the recorded state just before it, with the recorded inputs, and run to the next recorded event. Steps: 5464; steps with a mismatch: 3329.

| Component | Checked | Mismatches |
|---|---|---|
| C1 start or wait | 6772 | **1764** |
| C2 which order | 3143 | 0 |
| C3 which server | 3143 | 0 |
| timing | 5464 (steps) | **1565** |
| state bookkeeping | 5464 (steps) | 0 |

C1 counts decisions: a server free at the instant (after the completions at it) while one of the orders it can serve waits at its station, not taken by another server at that instant (orders arriving at the instant included). C2 and C3 count the real starts. Timing and bookkeeping are checked only in steps where every decision matched.

**Example mismatches** (time in minutes from the period start; order ids as in events.csv)

| Component | Day | Period | Time | What differed |
|---|---|---|---|---|
| C1 start or wait | 1 | 0 | 3.060 | real: no order starts; model: picker 1 starts order 1 |
| C1 start or wait | 1 | 0 | 6.270 | real: no order starts; model: picker 1 starts order 1, picker 2 starts order 2 |
| C1 start or wait | 1 | 0 | 9.060 | real: picker 1 starts order 1; model: picker 1 starts order 1, picker 2 starts order 2 |
| C1 start or wait | 1 | 0 | 12.006 | real: no order starts; model: picker 2 starts order 2 |
| C1 start or wait | 1 | 0 | 18.006 | real: picker 1 starts order 3; model: picker 1 starts order 3, picker 2 starts order 4 |
| C1 start or wait | 1 | 0 | 18.153 | real: the packer starts order 2; model: picker 2 starts order 4, the packer starts order 2 |
| timing | 1 | 0 | 15.022 | completions at this instant: real [1], model [] |
| timing | 1 | 0 | 15.796 | completions at this instant: real [2], model [] |
| timing | 1 | 0 | 24.925 | completions at this instant: real [3], model [] |


**Match rates** (stage 1 passes when every part matches in at least 95% of the cases checked and no step ends in an error): C1 start or wait 74.0% (below); C2 which order 100.0%; C3 which server 100.0%; timing 71.4% (below); state bookkeeping 100.0%.

**No surrogate in this round.** steps with an error is below 95% or in error. A wrong state makes the decisions that follow it look wrong, so the state is corrected first; surrogates for decisions still below the threshold are fitted once it passes.

