I reviewed round 2 and wrote `reports/round2.md`. I found no problem.

- **Logic:** the round-2 simulator reproduces all 240 real periods exactly when I replay the recorded arrivals, service times and start states. Capacity 8, the Server 2 threshold of 3, and the event ordering all match. Its `y1`, `y2` and `n_balk` agree with `history.jsonl`.
- **Service:** the lognormal fit is the MLE and matches `params.json`. Its quantiles are close to the data, and the conditional draw for in-service customers is correct.
- **Arrivals and free run:** simulated arrival counts per period match the data. Server 2 utilisation (z = −1.4) and balks per day (z = 1.2) are within noise of the real values.
- **Open point:** the real 15-day balk total of 114 is higher than the model's mean of about 92. Under the model with real arrivals fixed, the gap is about 1.8 standard deviations (P ≈ 0.04). That is not enough to call a model error. More days of data would settle it.
- **Minor:** the comment in `apply_server_rules` still says "at least 5". The code is correct.

VERDICT: NO PROBLEM FOUND