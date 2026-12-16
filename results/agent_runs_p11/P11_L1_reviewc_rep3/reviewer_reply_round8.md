I wrote `reports/round8.md`. The verdict is **PROBLEMS FOUND**.

Round 8 gives the same results as rounds 6 and 7, and the code and parameters are unchanged, so neither problem has been addressed for three rounds.

- **Congestion falls on the wrong days.** Busy data days (10, 11, 13) have most of the long waits, but the model puts its long waits on quiet days. For example, run 1 day 3 has waits of 43 to 106 minutes, where the data's day 3 never exceeds 22. The builder needs to check how the day factor is computed and reset each day, and the collector needs to describe the day effect.
- **Congestion is still lower overall.** For periods with a wait of 30 minutes or more, the model is about 40% below the data once scaled to 240 periods. The consultation fit (mean about 10.2 minutes, against about 12 in my hand sample) has not been refit. `fit.py` reads a file that is not in `data/`, so the parameters cannot be reproduced here.

I can review further rounds, but the results will not change until the builder changes the code and the collector updates the description.

VERDICT: PROBLEMS FOUND