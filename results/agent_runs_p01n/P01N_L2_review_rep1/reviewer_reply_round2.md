I wrote `reports/round2.md`. I found no problem in round 2: the three round-1 problems are fixed, and the simulator now reproduces the recorded data.

- **Logic:** Replaying all 240 recorded periods through the round-2 code gives the same event sequence as the real log in every period, and the same `y1`, `y2` and `n_balk`.
- **Residual service:** The conditional lognormal draw matches its target distribution, and drawn totals always exceed the elapsed service.
- **Fit:** `fit()` reproduces `params.json` exactly, and the lognormal passes the KS test on the service requirements (p = 0.27).
- **Whole-day run:** Free simulated days match the recorded per-period `y1`, `y2` and Server 2 starts closely.

One point I did not report as a problem: balking is somewhat lower in the simulation than in the data (90 expected vs 114 recorded across the 240 periods, z ≈ 1.3). That is not strong evidence, so the report says so and suggests more data would settle it.

Scratch scripts are in `tmp/`. Nothing under the protected folders was changed.

VERDICT: NO PROBLEM FOUND