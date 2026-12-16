Round 2 review is in `reports/round2.md`. The verdict is NO PROBLEM FOUND, with one watch item that I did not count as a problem.

- **Logic is correct.** With the threshold now at 3, the round 2 code reproduces the real event log in all 240 periods, including y1, y2 and n_balk. Its model log matches the code exactly.
- **Free-running output agrees with the data.** Server 2 busy fraction and mean time in system agree with the real per-period averages.
- **Watch item: balks run low in free-running mode.** Over all periods, simulated balks average 92 against 114 real (p ≈ 0.013). Periods 4 and 5 are each about 2% in the tail. The logic is exact on recorded inputs, and resampling the real service times does not close the gap. I found no day effect and no serial correlation in service times. I have not found a rule that explains it, so I left it as a watch item. The report says what would settle it.

VERDICT: NO PROBLEM FOUND