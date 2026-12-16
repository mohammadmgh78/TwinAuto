## Validation results (round1)

Data: days 1–15.

Stages: stage 1 does not pass; the later stage was not checked.

### Stage 1. Logic: step replay

Every instant with a real event was replayed: the simulator was started in the recorded state just before it, with the recorded inputs, and run to the next recorded event. Steps: 2892; steps with a mismatch: 1086.

| Component | Checked | Mismatches |
|---|---|---|
| C1 start or wait | 1934 | **337** |
| C2 which patient | 1934 | **119** |
| C3 which server | 1934 | 0 |
| timing | 2892 (steps) | 0 |
| state bookkeeping | 2892 (steps) | **630** |

C1 counts decisions: a server free at the instant (after the completions at it) while one of the patients it can serve waits at its station, not taken by another server at that instant (patients arriving at the instant included). C2 and C3 count the real starts. Timing and bookkeeping are checked only in steps where every decision matched.

**Example mismatches** (time in minutes from the period start; patient ids as in events.csv)

| Component | Day | Period | Time | What differed |
|---|---|---|---|---|
| C1 start or wait | 1 | 1 | 0.434 | real: doctor 2 starts patient 1; model: no patient starts |
| C1 start or wait | 1 | 1 | 13.743 | real: the nurse starts patient 3, doctor 2 starts patient 2; model: the nurse starts patient 3 |
| C1 start or wait | 1 | 1 | 15.795 | real: the nurse starts patient 4, doctor 3 starts patient 3; model: the nurse starts patient 4 |
| C1 start or wait | 1 | 2 | 16.789 | real: doctor 2 starts patient 7; model: no patient starts |
| C1 start or wait | 1 | 2 | 29.250 | real: the nurse starts patient 9, doctor 2 starts patient 8; model: the nurse starts patient 9 |
| C1 start or wait | 1 | 3 | 2.052 | real: doctor 3 starts patient 9; model: no patient starts |
| C2 which patient | 1 | 13 | 14.454 | real: doctor 3 starts patient 49; model: doctor 3 starts patient 56 |
| C2 which patient | 1 | 13 | 21.233 | real: doctor 2 starts patient 50; model: doctor 2 starts patient 56 |
| C2 which patient | 1 | 13 | 26.082 | real: doctor 3 starts patient 51; model: doctor 3 starts patient 56 |
| C2 which patient | 1 | 13 | 29.513 | real: doctor 2 starts patient 52; model: doctor 2 starts patient 56 |
| C2 which patient | 1 | 14 | 5.670 | real: doctor 3 starts patient 54; model: doctor 3 starts patient 56 |
| C2 which patient | 1 | 14 | 6.052 | real: doctor 2 starts patient 55; model: doctor 2 starts patient 56 |
| state bookkeeping | 1 | 1 | 18.885 | state at 21.687: real ({'triage_queue': [], 'doctor_queue': [4]}, [None, 2, 3]), model ({'triage_queue': [], 'doctor_queue': []}, [None, 2, 3]) |
| state bookkeeping | 1 | 1 | 23.896 | state at 26.475: real ({'triage_queue': [], 'doctor_queue': [5]}, [6, 2, 4]), model ({'triage_queue': [], 'doctor_queue': []}, [6, 2, 4]) |
| state bookkeeping | 1 | 1 | 26.475 | state at 27.711: real ({'triage_queue': [], 'doctor_queue': [5, 6]}, [None, 2, 4]), model ({'triage_queue': [], 'doctor_queue': [5]}, [None, 2, 4]) |


**Match rates** (stage 1 passes when every part matches in at least 95% of the cases checked and no step ends in an error): C1 start or wait 82.6% (below); C2 which patient 93.8% (below); C3 which server 100.0%; timing 100.0%; state bookkeeping 78.2% (below).

**No surrogate in this round.** state bookkeeping is below 95% or in error. A wrong state makes the decisions that follow it look wrong, so the state is corrected first; surrogates for decisions still below the threshold are fitted once it passes.

