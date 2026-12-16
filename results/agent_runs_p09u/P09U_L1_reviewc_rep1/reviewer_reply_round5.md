The round-5 report is at `reports/round5.md`. The round-5 model still does not reproduce the real help desk, and nothing has changed in its behaviour since round 2.

- **Agent 3 is still overused.** The model gives 813 Agent 3 starts per 15-day run against 496 in the real log (20.6% of starts against 12.6%).
- **Rounds 2 to 5 give identical results.** The code changes since round 2 altered comments or equivalent conditions, so the totals and the first 20 output rows are the same every time.
- **Next step:** the collector should measure the real rule for Agent 3 from the log, using the count described in the report. The builder should then change the behaviour, not the comments, and compare the new results with the targets of about 496 Agent 3 starts and about 150 direct starts per 15 days.
- **Not checked:** the service parameters (`fit.py` still reads a `history.jsonl` file that is not in `data/`), a full per-period comparison of y1–y4, and whether the runner converts the window's completion times to the period scale.

VERDICT: PROBLEMS FOUND