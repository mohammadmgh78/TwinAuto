# Round 2 review

## Problems found

### 1. The arrival rate is constant over the day in the model; in the real data it varies strongly by period (description, arrivals)

- **What the model does.** `simulator.py` draws Poisson arrivals with one rate per class for the whole day (lines 88–100; `lambda_P`, `lambda_S` in `params.json`). Calls per 30-minute period are therefore flat in expectation.
- **What the real system does.** The number of calls (arrivals plus balks) in each period, summed over 15 days, is very uneven:

  | Period | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 |
  |---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
  | Calls | 187 | 220 | 327 | 413 | 453 | 418 | 280 | 193 | 237 | 376 | 426 | 458 | 395 | 323 | 235 | 188 |

  The total is 5,129, which matches. The peaks are periods 3–5 and 9–12 (about 2.4 times the calls of periods 0, 7 and 15). A constant rate would give about 320 calls per period, and no period would differ this much from that mean.
- **Model check.** Run 1 of `model_results/round2/events.csv` has 302 calls in period 0, 325 in period 4 and 318 in period 11. It is flat, unlike the data.
- **Effect on the results.** The real waits and balks in `data/outputs.csv` are concentrated in the same peak periods (for example, Standard balk shares of 0.73 in day 10 period 4 and 0.60 in period 5). A flat arrival rate spreads the same calls evenly, so the queue does not reach the balk thresholds in the peaks. This is the most likely cause of Problem 2.
- **What the rule should be.** Model arrivals as Poisson processes with one rate per class and per period, `lambda_{c,p}`, for the 16 periods. Estimate each as calls of class `c` in period `p` over 15 days × 30 minutes. Check the per-period totals (the table above) against the fitted rates. This departs from the description's "one rate per type for the whole day", which the data contradict. The decision maker's note says to follow the evidence, so the collector should record this change in `conversation.md`.

### 2. Standard calls balk far too rarely; Premium balks are also too rare (model result, follows from Problem 1)

- **Model.** Standard: 820 balks of 31,451 calls (2.6%), about 5.5 balks per day. Premium: 5 balks of 19,921 calls (0.03%), about 0.03 per day across all 150 run-days.
- **Real data.** Standard: 266 balks of 3,151 calls (8.4%), about 17.7 balks per day. Premium: 4 balks of 1,978 calls (0.2%), about 0.27 per day.
- **What the rule should be.** Fix Problem 1 first and re-check the balk rates against the real ones. If Standard balks are still too rare after that, check the service-time parameters (see Problem 4), because the total queue length depends on the load and not on the priority order.

### 3. The round-2 Standard threshold (2.1 minutes, no Premium override) contradicts one real case (description, rules 1–2)

- **What the model does.** `_STANDARD_PATIENCE = 2.1` (line 15). When a Standard caller has waited at least 2.1 minutes, that caller is taken before any Premium caller, however long the Premium caller has waited.
- **What the real system does.** On day 1, at 156.07 minutes, an agent became free. Standard caller 106 had waited 2.51 minutes, and Premium caller 103 had waited 8.34 minutes. The real system started Premium caller 103. The round-2 rule would start caller 106. The same window shows that Standard callers waiting 1.70 min (105 at 154.05) and 2.42 min (78 at 131.44) were treated consistently with a threshold near 2 minutes, but no case in the window shows a Standard caller who waited more than 2.5 minutes passing a Premium caller who waited more than 8 minutes.
- **What the rule should be.** Add a Premium override: a Premium caller who has waited about 8 minutes (between 7.4 and 8.3 in the data) is taken first. Otherwise, a Standard caller who has waited about 2 minutes or more (between 1.7 and 2.4 in the data) is taken before Premium callers. Otherwise the Premium caller who has waited the longest is taken. This is a candidate rule from one 40-minute window; it should be confirmed on all 15 days.

### 4. `params.json` is unchanged and still cannot be reproduced from `data/` (model code, carried from round 1)

- `params.json` is byte-for-byte the same values as in round 1 (`mu = 0.99662`, `sigma = 0.52986`, `lambda_P = 0.27472`, `lambda_S = 0.43764`). `fit.py` still reads `history.jsonl`, which is not in `data/`. The lognormal parameters have still not been verified against the data.
- **What the rule should be.** Regenerate the fit from `data/events.csv` (service time = `depart` minus `start` for each call, and per-period arrival counts), and include the code that produces it. Once the arrival and priority rules are updated, the fit should be redone on the same data.

## What I checked

- **Round-1 departure bug is fixed.** `simulator.py` lines 168–169 now set `busy[dep_k] = None` on a call's end, so an agent is freed and dispatch runs again. Round-2 events have 50,465 `start` events across 150 run-days (about 336 per run-day; real about 324) and 50,151 `depart` events (the difference is calls still in service at day end). No spurious `depart` events at period boundaries remain.
- **Outputs are complete.** `outputs.csv` has 2,400 rows, with waits (`y1`, `y2`) present in every row. The model's balk shares are no longer 1.0 throughout.
- **Arrivals per class in total.** Model: 19,921 Premium and 31,451 Standard calls over 150 run-days (about 133 and 210 per day; real 132 and 210). **Consistent in total** (but see Problem 1 on the shape).
- **Balk thresholds.** `_BALK_THRESHOLD = {'P': 8, 'S': 5}` (line 14) and `len(queue) >= threshold` (line 179). Consistent with the real balk at 123.96 (five Standard callers waiting).
- **Dispatch order and FIFO within class.** Agents 1–3 in order (line 132); the oldest Premium caller (line 143) and oldest Standard caller (line 136). **Correct as written.**
- **Round-2 rule on the window cases.** Standard callers at 122.39 (3.84 min, vs Premium 70 at 1.66), 124.19 (4.58, vs 70 at 3.47), 124.37 (3.89, vs 70 at 3.65), 131.44 (2.42, vs Premium 76 at 5.23), 133.62 (4.31, vs 76 at 7.41) and 155.02 (2.67, vs Premium 103 at 7.29) are all consistent with the 2.1-minute rule. The 156.07 case is not (Problem 3).

VERDICT: PROBLEMS FOUND
