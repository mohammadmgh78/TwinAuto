**Round 7: the description was not changed, so the model was not rebuilt or reviewed again. The round 6 report below still stands.**

**Round 6: the description was not changed, so the model was not rebuilt or reviewed again. The round 5 report below still stands.**

**Round 5: the description was not changed, so the model was not rebuilt or reviewed again. The round 4 report below still stands.**

# Round 4 review

## Problems found

### 1. The Premium override is set at 12 minutes, which contradicts a real case and leaves the Premium waits too long (description, rules 1–2; model `_PREMIUM_PATIENCE` line 15)

- **What the model does.** `dispatch` (lines 138–149) takes the longest-waiting Premium caller first, but only if that caller has waited at least `_PREMIUM_PATIENCE = 12.0` minutes. Otherwise a Standard caller who has waited at least `_STANDARD_PATIENCE = 2.1` minutes goes first. Then the Premium caller is taken, and the Standard caller only if no Premium is waiting.
- **What the real system does.** At minute 156.07 on day 1, an agent became free. Premium caller 103 had waited 8.34 minutes and Standard caller 106 had waited 2.51 minutes. The real system started Premium caller 103. Under the round-4 rule, Premium 103 is below 12 minutes, so Standard caller 106 would be started instead. This contradicts the real case.
- **Where the threshold should sit.** Two real cases in the day-1 window bound it. At 133.62, Premium caller 76 had waited 7.41 minutes, and the real system started Standard caller 79 (waited 4.31). At 156.07, Premium caller 103 had waited 8.34 minutes and was started. So the Premium override threshold lies between 7.41 and 8.34 minutes. Nothing in the data supports 12 minutes. The real period means for Premium waits never reach 8 (largest 7.86), which points the same way.
- **Evidence (round-4 results).** The Premium period means remain at 8 minutes or more in the same 7 rows as round 3, with almost the same values:

  | Run | Day | Period | y1 (round 4) | y1 (round 3) |
  |---|---|---|---|---|
  | 1 | 3 | 5 | 9.75 | 9.85 |
  | 1 | 15 | 3 | 8.62 | 8.62 |
  | 1 | 15 | 5 | 8.69 | 8.69 |
  | 6 | 4 | 10 | 8.79 | 8.45 |
  | 6 | 15 | 12 | 9.38 | 9.47 |
  | 8 | 8 | 11 | 8.64 | 8.81 |
  | 10 | 14 | 14 | 8.45 | 8.45 |

  The real data has no period mean at or above 8 minutes. The model's Standard waits in these periods are 2–5 minutes, so the Premium waits are not being kept down by the 12-minute override.
- **What the rule should be.** Set the Premium override to about 8 minutes (anywhere in 7.5–8.3 fits the data). Keep the Standard threshold at about 2 minutes (the data give 1.7–2.4). Then re-check the Premium period means against the 15 days of data: none should reach 8 minutes, as in the real data.

## What I checked

- **Balk counts are unchanged from round 3, as expected.** The number of calls in the queue does not depend on the priority order, so the change to the priority rule should not change balks. Round 4 gives 2,450 Standard balks of 31,477 calls (7.8%; real 8.4%) and 26 Premium balks of 19,971 (0.13%; real 0.2%). These are identical to round 3, which is consistent with the balk logic being unaffected by the priority change. **Consistent.**
- **Arrivals.** Premium 19,945 and Standard 29,027 `arrive` events over 150 run-days, which is the same as round 3. Per-period rates are unchanged in `params.json`, so the shape check from round 3 still holds. **Consistent.**
- **Starts and outputs.** 48,960 `start` events over 150 run-days (about 326 per run-day; real about 324). No blank rows in `outputs.csv`: all 2,400 rows have waits. **Consistent.**
- **Balk threshold code.** `_BALK_THRESHOLD = {'P': 8, 'S': 5}` and `len(queue) >= threshold` (lines 14, 183). **Correct as written.**
- **Standard threshold.** The 2.1-minute threshold is consistent with the real cases in the day-1 window at 122.39, 124.19, 124.37, 131.44, 133.62 and 155.02 (Standard waits 2.4–4.6 minutes taken ahead of waiting Premium callers). **Consistent** with the data.
- **Agent order and FIFO within class.** Agents 1–3 in order (line 133); oldest Premium (line 139) and oldest Standard (line 137). **Correct as written.**
- **Still open (carried from rounds 1–3).** `fit.py` reads `history.jsonl`, which is not in `data/`, so the parameters cannot be regenerated from the folder. The lognormal `mu` (0.99662) and `sigma` (0.52986) are unchanged from round 1 and remain unverified.

VERDICT: PROBLEMS FOUND
