# Round 1 review

## Problems found

### 1. The model never frees an agent after a call ends, so service stops after the first few calls (model code)

- **What the model does.** In `model/sim/simulator.py`, the event loop on a departure (lines 167–172) sets `busy[dep_k]['depart'] = float('inf')` but never sets `busy[dep_k]` to `None`. `dispatch` (line 133) skips every agent with `busy[k] is not None`, so after its first call each agent is blocked for good. Calls in service at a period end are also carried into the next period's state with their finished service still attached (`servers_out`, lines 199–210). In the next period they "depart" at the period start.
- **What the real system does.** An agent becomes free when its call ends and then takes the next caller. In the real data there are 4,858 `start` events over 15 days (about 324 per day).
- **Evidence (round1 results).**
  - `model_results/round1/events.csv` has 450 `start` events across 10 runs × 15 days, which is about 3 per day-run.
  - Run 1, day 1: the only starts are callers 1, 2 and 3, at 1.88, 2.75 and 3.36 min. Agent 1 departs at 4.17 min, and agent 2 and agent 3 depart at 7.14 and 7.09 min. Caller 4 (Standard, arrived 3.72) is waiting at 4.17 min, yet is never started, and no caller is started after 3.36 min for the rest of the day.
  - Run 1, day 1 has a spurious `depart` for all three agents at exactly 30.0, 60.0, 90.0, …, 450.0 min. The real data has no departures at period boundaries.
  - `model_results/round1/outputs.csv`: 2,250 of 2,400 rows have blank `y1` and `y2`, so no caller started in that period. 2,227 of 2,400 rows have `y3 = y4 = 1.0`.
  - Balk shares across all runs: Premium 18,793 of 19,715 calls balk (95.3%), Standard 30,815 of 31,543 (97.7%). The real data has 4 of 1,978 Premium calls balk (0.2%) and 266 of 3,151 Standard calls (8.4%).
- **What the rule should be.** Set `busy[dep_k] = None` when a call departs, then run dispatch so the freed agent takes the next caller under the priority rules. At a period end, carry forward only calls still in service (`depart > t_stop`), with their remaining service. Do not carry finished calls.

### 2. The written priority rule does not match the real data (description, rule 1 and rule 2)

- **What the description says.** An agent takes the Standard caller who has waited the longest only if that caller has waited at least 5 minutes. Otherwise it takes the Premium caller who has waited the longest.
- **What the real system does.** In day 1, minutes 120–160, a Standard caller who had waited 2.4–4.6 minutes was started ahead of a Premium caller who had been waiting longer and had not yet reached 8 minutes. Six cases:

  | Time (min) | Agent | Started (Standard, wait) | Premium waiting (wait) | Written rule says |
  |---|---|---|---|---|
  | 122.39 | 1 | caller 66 (3.84) | caller 70 (1.66) | Premium 70 |
  | 124.19 | 1 | caller 67 (4.58) | caller 70 (3.47) | Premium 70 |
  | 124.37 | 2 | caller 69 (3.89) | caller 70 (3.65) | Premium 70 |
  | 131.44 | 2 | caller 78 (2.42) | caller 76 (5.23) | Premium 76 |
  | 133.62 | 1 | caller 79 (4.31) | caller 76 (7.41) | Premium 76 |
  | 155.02 | 1 | caller 105 (2.67) | caller 103 (7.29) | Premium 103 |

  Other cases in the same window do follow the written rule: at 129.27 Premium 70 (waited 8.55) was started ahead of Standard 78 (0.25); at 129.43 Premium 75 (3.22) was started ahead of Standard 78 (0.41) and 79 (0.11); and at 156.07 Premium 103 (8.34) was started ahead of Standard 106 (2.51).
- **Candidate rule consistent with all the cases above** (one window only, so to be confirmed on all 15 days): a Premium caller who has waited about 8 minutes or more is taken first. Otherwise a Standard caller who has waited about 2 minutes or more (somewhere between 1.7 and 2.4 min) is taken ahead of Premium callers. Otherwise the Premium caller who has waited the longest is taken. The 5-minute threshold in the description is not supported by this window.
- **What the rule should be.** Please re-derive the priority thresholds from all days of `data/events.csv` before the next round. Check at each `start` event which waiting callers were available and which class and wait were chosen. Until then, the 5-minute threshold should not be treated as confirmed. Note that the model implements the written rule, so it will still disagree with the data after Problem 1 is fixed.

### 3. `fit.py` cannot reproduce `params.json` from the data folder (model code, reproducibility)

- `model/sim/fit.py` reads `history.jsonl` from the data folder. There is no such file in `data/`, which has `events.csv` and `outputs.csv` only. The parameters in `params.json` therefore cannot be regenerated from the data provided.
- The arrival rates are consistent with the counts (see below), but I could not check `mu` and `sigma` by reading, so I have not verified the lognormal fit.
- **What the rule should be.** `fit.py` should estimate the inputs from `data/events.csv` (arrival counts per class, and service times from `start` to `depart` per agent-call), or the code that produced `params.json` should be included.

## What I checked

- **Arrival rates.** Real data: 1,974 Premium and 2,885 Standard `arrive` rows, plus 4 and 266 balks, give 1,978 and 3,151 calls, which is what `params.json` records (`n_calls`). `lambda_P = 1978 / (15 × 480) = 0.27472` and `lambda_S = 3151 / 7200 = 0.43764` match `params.json`. In the model, Premium calls are 19,715 over 150 day-runs (about 131 per day, real about 132) and Standard calls are 31,543 (about 210 per day, real about 210). **Correct.**
- **Poisson arrivals.** `simulator.py` lines 88–100 draw independent exponential interarrivals per class with rate `lambda_c`, which is the Poisson process in the description. **Correct.**
- **Balk thresholds.** `_BALK_THRESHOLD = {'P': 8, 'S': 5}` (line 14), compared with the number waiting (`len(queue) >= threshold`, line 179). In the real data, at 123.96 Standard caller 73 balks with five Standard callers waiting (67, 69, 70, 71, 72), consistent with the threshold of 5. **Correct in code and consistent with the data.**
- **Service distribution.** Lognormal draws at lines 30 and 113. **Correct in form.** The parameter values are not verified (see Problem 3).
- **Agent order.** `dispatch` offers agents 1, 2, 3 in order (line 132). **Correct as written.**
- **Rule 3 and FIFO within class.** When no Premium caller is waiting, the Standard caller who waited longest is taken. Premium callers are chosen oldest first. Both are coded correctly (lines 135–145). **Correct as written**, but see Problem 2 for whether the written rule matches the data.
- **Output definitions.** `y1` to `y4` are computed from starts and calls in the period (lines 192–195). **Correct.**
- **Data consistency.** 4,859 arrivals + 270 balks = 5,129 calls, which matches the fitted call count. 4,858 starts and 4,843 departures; the 15 calls still in service at day end correspond to one per day.

VERDICT: PROBLEMS FOUND
