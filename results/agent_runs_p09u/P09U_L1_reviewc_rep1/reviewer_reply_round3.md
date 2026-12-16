The round-3 report is at `reports/round3.md`. The round-3 model still does not reproduce the real help desk, and the main problem from round 2 is unchanged.

- **Agent 3 is still overused.** The model gives 813 Agent 3 starts per 15-day run against 496 in the real log (20.6% of starts against 12.6%). Round 1, with the threshold rule and no window, matched the real count at about 504.
- **The round-3 change does nothing.** Restricting the window to arrivals that find the queue empty is equivalent to round 2's rule in every reachable state. The outputs match round 2 exactly in the totals and in the sampled rows, which is what the code should produce.
- **What the collector should do:** measure the real rule from the log before changing the code. The report sets out a count to make from the real data and a target of about 496 Agent 3 starts and about 150 direct starts per 15 days.
- **Not checked:** the runner that carries the window across periods, the service parameters (`fit.py` still reads a `history.jsonl` file that is not in `data/`), and a full per-period comparison of the y1–y4 outputs.

VERDICT: PROBLEMS FOUND