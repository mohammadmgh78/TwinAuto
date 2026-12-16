The round-4 report is at `reports/round4.md`. The round-4 model still does not reproduce the real help desk, and the Agent 3 problem from rounds 2 and 3 is unchanged.

- **Agent 3 is still overused.** The model gives 813 Agent 3 starts per 15-day run against 496 in the real log (20.6% of starts against 12.6%).
- **The round-4 change has no effect on the results.** The window logic is the same as round 3's; only the comments changed. The totals and the first 20 output rows are identical to round 2 and round 3.
- **The window's timing is not verified.** The code compares completion times from `today['completions']` with period-relative times. Whether the runner converts them to a common scale cannot be checked, because the runner is not in `model/sim/`.
- **What the collector should do:** measure the real window rule in the log before changing the code. The report gives the count to make and a target of about 496 Agent 3 starts per 15 days.
- **Not checked:** the service parameters, because `fit.py` reads a `history.jsonl` file that is not in `data/`, and a full per-period comparison of the y1–y4 outputs.

VERDICT: PROBLEMS FOUND