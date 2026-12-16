## Validation results (surrogate_p12_c1)

Data: days 1–15.

### Part 1. Logic: step replay

Every instant with a real event was replayed: the simulator was started in the recorded state just before it, with the recorded inputs, and run to the next recorded event. Steps: 5464; steps with a mismatch: 3.

| Component | Checked | Mismatches |
|---|---|---|
| C1 start or wait | 6772 | **3** |
| C2 which order | 3143 | 0 |
| C3 which server | 3143 | 0 |
| timing | 5464 (steps) | 0 |
| state bookkeeping | 5464 (steps) | 0 |

C1 counts decisions: a server free at the instant (after the completions at it) while one of the orders it can serve waits at its station, not taken by another server at that instant (orders arriving at the instant included). C2 and C3 count the real starts. Timing and bookkeeping are checked only in steps where every decision matched.

**Example mismatches** (time in minutes from the period start; order ids as in events.csv)

| Component | Day | Period | Time | What differed |
|---|---|---|---|---|
| C1 start or wait | 4 | 6 | 1.345 | real: the packer starts order 42; model: picker 1 starts order 46, the packer starts order 42 |
| C1 start or wait | 5 | 5 | 13.378 | real: the packer starts order 38; model: picker 1 starts order 43, picker 2 starts order 44, the packer starts order 38 |
| C1 start or wait | 8 | 5 | 6.386 | real: the packer starts order 32; model: picker 1 starts order 37, picker 2 starts order 38, the packer starts order 32 |

