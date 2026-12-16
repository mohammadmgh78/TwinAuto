# Round 3 review

## Problems found

### 1. Premium callers wait far too long in the model: no Premium override in the priority rule (description, rules 1–2; model `_STANDARD_PATIENCE` line 15)

- **What the model does.** `dispatch` (lines 136–145) takes a Standard caller whenever the longest-waiting Standard caller has waited at least `_STANDARD_PATIENCE = 2.1` minutes, however long the Premium callers have waited. Premium callers are served only when no Standard caller has reached 2.1 minutes.
- **What the real system does.** Premium callers do not wait long on average. The largest period mean for Premium waits in `data/outputs.csv` is 7.86 minutes (day 10, period 5), and no period reaches 8. In the day-1 window (minutes 120–160), a Premium caller who had waited 8.34 minutes (caller 103, at 156.07) was started ahead of a Standard caller who had waited 2.51 minutes (caller 106). The round-3 rule would start caller 106.
- **Evidence (round-3 results).** `model_results/round3/outputs.csv` has 7 rows out of 2,400 in which the mean Premium wait is 8 minutes or more:

  | Run | Day | Period | y1 (Premium wait) | y2 (Standard wait) |
  |---|---|---|---|---|
  | 1 | 3 | 5 | 9.85 | 2.92 |
  | 1 | 15 | 3 | 8.62 | 2.55 |
  | 1 | 15 | 5 | 8.69 | 3.04 |
  | 6 | 4 | 10 | 8.45 | 3.87 |
  | 6 | 15 | 12 | 9.47 | 3.94 |
  | 8 | 8 | 11 | 8.81 | 4.32 |
  | 10 | 14 | 14 | 8.45 | 1.99 |

  In these periods the Standard waits are 2–4 minutes, just above the 2.1-minute threshold. This is the pattern the missing Premium override predicts. The real data has no such rows.
- **What the rule should be.** Add a Premium override ahead of rule 1: a Premium caller who has waited about 8 minutes is taken first. The override threshold lies between 7.4 and 8.3 minutes in the day-1 window. Then keep the Standard threshold (about 2 minutes; the window gives 1.7–2.4) and the Premium-first rule. Re-check the Premium wait distribution (period means at or above 8 minutes) against the 15 days of data after the change.

## What I checked

- **Balk rates now match.** Model: 2,450 Standard balks of 31,477 calls (7.8%); real 266 of 3,151 (8.4%). Model: 26 Premium balks of 19,971 calls (0.13%); real 4 of 1,978 (0.2%). Standard balks per day: about 16 in the model, 18 in the data. **Consistent.** The Premium rate is also in the same range (small counts).
- **Arrival shape by period.** Per-period rates in `params.json` sum to 1,978 Premium and 3,151 Standard calls. For periods 0, 4 and 11, the sums of Premium and Standard rates × 450 are 187, 453 and 458, which match the real calls summed over 15 days. Run 1 in `model_results/round3/events.csv` gives 206, 439 and 458 calls in periods 0, 4 and 11. **Consistent.**
- **Departure and start logic.** 48,960 `start` events over 150 run-days (about 326 per run-day; real about 324). 48,759 `depart` events (the difference is calls in service at day end). No blank rows in `outputs.csv` (all 2,400 rows have waits). **Consistent.**
- **Premium waits of 5 minutes or more.** 147 of 2,400 model rows (6.1%); 12 of 240 real rows (5.0%). **Consistent in frequency**, but see Problem 1 for the upper tail.
- **Queue and balk logic.** `_BALK_THRESHOLD = {'P': 8, 'S': 5}` and `len(queue) >= threshold` (lines 14, 179). **Correct as written.**
- **Dispatch order and FIFO within class.** Agents 1–3 in order (line 132), oldest Premium (line 143), oldest Standard (line 136). **Correct as written.**
- **Parameter fit (partly).** `fit.py` now estimates per-period rates with 16 periods (lines 46–52) and the rate totals agree with the data (above). The lognormal `mu` and `sigma` are unchanged from round 1 (`0.99662`, `0.52986`). I could not verify them by reading.

## Still open (carried from earlier rounds)

- **`fit.py` still reads `history.jsonl`, which is not in `data/`.** The per-period rates in `params.json` could not be regenerated from the folder, and the `mu` and `sigma` values are unverified. Please regenerate the fit from `data/events.csv` (service time = `depart` − `start` per call) and include the code that produced it. This was raised in rounds 1 and 2 and is unresolved.

VERDICT: PROBLEMS FOUND
