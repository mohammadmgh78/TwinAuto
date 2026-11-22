I did one more review pass and didn't find anything that justifies another change.

- **Interface:** the interface checks passed with the final parameters: `params=None`, missing call durations, partly fixed inputs, and the same results for the same seed. `fit()` also works on a different folder (`tmp/train`) and returns plain JSON-compatible values.
- **Behaviour:** the previous round's validation still stands. Fully simulated waits are well calibrated in every period. Simulated and observed lost-caller counts match per period, and the error on waits when replaying history is close to the model's own random noise.
- **Remaining mismatches:** the model slightly underestimates Standard waits in period 7 (about 20.0 vs 22.5 minutes) and on held-out days with high cutoffs. Both are in the size I'd expect from the cutoff varying day to day. Trying to fit them more closely would mostly fit noise, so I've left them.

The model as it stands:
- **Arrivals:** Poisson, with a constant rate for each class in each half-hour period.
- **Dispatch:** a caller who arrives while an agent is free goes straight to the lowest-numbered free agent. Otherwise, agents only take from the queue when a call arrives or ends.
- **Agent 2:** takes no new calls in periods 5–6 and comes back from period 7.
- **Agent 3:** pauses briefly after a call now and then; this is a small effect.
- **Queue rule:** the longest-waiting caller is served first, whatever their class. The exception is that half of Standard callers jump the queue once they have waited past that day's cutoff (about 2.4–6.8 minutes).
- **Abandonment:** about 45% of Standard callers are impatient and hang up after about 4 minutes on average. Premium callers never hang up.
- **Service time:** lognormal with a base mean of about 3 minutes, ×1.5 for Agent 3, and ×1.5 for callers who waited about 3 minutes or more.

Files read since my previous message: `sim/README.md`.

FINAL