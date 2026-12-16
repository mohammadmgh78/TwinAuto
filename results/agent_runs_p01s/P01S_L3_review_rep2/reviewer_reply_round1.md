I wrote `reports/round1.md`. The round-1 simulator does not reproduce the real help desk, and the cause is the description's rules, not the builder's code. The code follows the description exactly: its own log matches `model_log/round1.csv` in all 240 periods.

The three rule errors in the description:

1. **Capacity is 8, not 7.** Arrivals are admitted with 7 already in the system (162 times). All 114 balks happen with exactly 8 present.
2. **Server 2 starts at 3 waiting, not 5.** All 1,071 real Server 2 starts happen with 3 or more waiting, and the queue never holds 3 or more with Server 2 idle at the end of an instant.
3. **Server 2 takes the front of the queue, not the back.** All 1,071 real Server 2 starts take the customer who has waited longest.

As evidence, I made a diagnostic copy of the round-1 simulator in `tmp/` with only these three changes. On all 240 periods, with the recorded inputs, it reproduces the real event log exactly, including balks, y1 and y2. The round-1 code as submitted differs from the real log in 164 of 240 periods.

The input models check out. The arrival rates and the lognormal service fit both match the data, and the builder's `fit.py` reproduces `params.json`. The split-window logic is also correct. The full list of checks is in the report.

The scratch scripts are in `tmp/`. Nothing in `documents/`, `description/`, `data/`, `submission/` or `model_log/` was changed.

VERDICT: PROBLEMS FOUND