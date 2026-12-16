I wrote `reports/round4.md`. The round-4 model still fails on Premium waits, and the 12-minute threshold it uses is not supported by the data.

**Problems found**
1. **The Premium override is set at 12 minutes, which contradicts a real case and leaves Premium waits too long.**
   - At 156.07 minutes on day 1, the real system started a Premium caller who had waited 8.34 minutes ahead of a Standard caller who had waited 2.51 minutes. The round-4 rule would start the Standard caller.
   - Another real case (133.62, Premium waiting 7.41 minutes) bounds the threshold, so it should be between 7.41 and 8.34 minutes. The report recommends about 8.
   - In the model's outputs, 7 periods still have a mean Premium wait of 8 minutes or more (up to 9.4). The real data never reaches 8 minutes.

**What checks out**
- Balk counts are identical to round 3 (Standard 8%, Premium 0.13%), as expected, since changing the priority order does not change how many calls are queued.
- Arrival counts and per-period rates are unchanged and consistent with the data.
- Starts and output rows are complete.

**Still open:** `fit.py` still reads `history.jsonl`, which is not in `data/`, so the lognormal parameters remain unverified.

VERDICT: PROBLEMS FOUND