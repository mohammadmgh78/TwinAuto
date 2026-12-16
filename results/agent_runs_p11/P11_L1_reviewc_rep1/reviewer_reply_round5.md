I wrote `reports/round5.md`. Round 5 adds no new model: the `fit.py` change is broken, so its output was never used.

**Problems found:**

1. **`fit.py` cannot run on the data folder.** It opens `data/history.jsonl` first, which does not exist. Even past that, it reads a `period` column that `events.csv` does not have (the columns are `day, time, event, id, server, cls`). It also still takes triage and consultation durations from the missing history file, rather than pairing `start` and `depart` rows in `events.csv`.

2. **Round 5 is identical to round 4.** `params.json` has the same values, `simulator.py` is unchanged, and the outputs match round 4 row for row. Either the script was not run or its output was not saved.

3. **The consultation fit is still unchecked.** This is the open lead from round 4 (on real day 7, consultations averaged 11.7 minutes against the model's 10.2). It needs the pooled durations from `events.csv`, which `fit.py` does not yet derive.

**Checked and correct:** the per-period arrival rates match the real data exactly. The real 15-day counts are 39, 49, 61, 83, 77, 83, 68, 50, 51, 57, 79, 74, 62, 48, 60, 38, which equal 450 × each rate. The urgent share is 278 of 979 (0.2840), matching `p_urgent`. The queue, class and dispatch rules are unchanged and correct.

VERDICT: PROBLEMS FOUND