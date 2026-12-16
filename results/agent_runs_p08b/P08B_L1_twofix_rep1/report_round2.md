## Validation results (round2)

Data: days 1–15.

Stages: stage 1 does not pass; the later stage was not checked.

### Stage 1. Logic: step replay

Every instant with a real event was replayed: the simulator was started in the recorded state just before it, with the recorded inputs, and run to the next recorded event. Steps: 9972; steps with a mismatch: 392.

| Component | Checked | Mismatches |
|---|---|---|
| C1 start or wait | 4858 | 0 |
| C2 which caller | 4858 | **392** |
| C3 which server | 4858 | 0 |
| timing | 9972 (steps) | 0 |
| state bookkeeping | 9972 (steps) | 0 |

C1 counts decisions: a server free at the instant (after the completions at it) while one of the callers it can serve waits at its station, not taken by another server at that instant (callers arriving at the instant included). C2 and C3 count the real starts. Timing and bookkeeping are checked only in steps where every decision matched.

**Example mismatches** (time in minutes from the period start; caller ids as in events.csv)

| Component | Day | Period | Time | What differed |
|---|---|---|---|---|
| C2 which caller | 1 | 4 | 2.385 | real: agent 1 starts caller 66; model: agent 1 starts caller 70 |
| C2 which caller | 1 | 4 | 4.189 | real: agent 1 starts caller 67; model: agent 1 starts caller 70 |
| C2 which caller | 1 | 4 | 4.371 | real: agent 2 starts caller 69; model: agent 2 starts caller 70 |
| C2 which caller | 1 | 4 | 5.246 | real: agent 3 starts caller 71; model: agent 3 starts caller 70 |
| C2 which caller | 1 | 4 | 7.194 | real: agent 2 starts caller 72; model: agent 2 starts caller 70 |
| C2 which caller | 1 | 4 | 9.253 | real: agent 2 starts caller 74; model: agent 2 starts caller 70 |


**Match rates** (stage 1 passes when every part matches in at least 95% of the cases checked and no step ends in an error): C1 start or wait 100.0%; C2 which caller 91.9% (below); C3 which server 100.0%; timing 100.0%; state bookkeeping 100.0%.

**Surrogate rules.**

- `c2` (which class): a surrogate is in the builder's `surrogates/`. On recorded days not used to fit it, it agrees with 98.8% of the real decisions (1367 on all days; models tried: logistic regression 82.6%, tree (depth 4) 98.8%).

