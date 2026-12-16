I wrote `reports/round2.md`. The verdict is **NO PROBLEM FOUND**.

The round 2 change fixes the round 1 problem: the Server 2 threshold is now 3 waiting customers, in both the description and the simulator. The rest of the round 2 submission is unchanged from round 1, so the fit and parameters are unchanged too.

- **Replay of recorded periods:** the round 2 simulator reproduces the real event log, `y1`, `y2` and `n_balk` in all 240 periods.
- **Mid-period restart:** starting from states rebuilt at t = 15 and t = 7.5 min, it matches the real events and outputs in all 240 periods at both points.
- **Builder's own log:** `model_log/round2.csv` matches `data/events.csv` period by period.

Two things I did not test directly. The conditional draw for a customer already in service (`total = None`) is not exercised by the recorded-state tests, so I checked its formula by reading it. The fit is not re-tested on another folder; the parameters are the same as round 1, which I had already checked against the data.

Scratch scripts are in `tmp/`. Nothing in `submission/`, `data/`, `description/` or `model_log/` was changed.