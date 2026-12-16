# Round 8 review

## Problems found

### 1. Standard waits are too short and Premium waits too long in the model: the class split of long waits does not match the data (description, rules 2 and 3; model `_STANDARD_PATIENCE` line 16)

- **What the model does.** `dispatch` (lines 138–149) takes a Premium caller first if one has waited 8 minutes or more (`_PREMIUM_PATIENCE = 8.0`). Otherwise it takes the longest-waiting Standard caller if that caller has waited 2.1 minutes or more (`_STANDARD_PATIENCE = 2.1`). Otherwise it takes the longest-waiting Premium caller.
- **What the real system does.** In `data/outputs.csv`, Standard waits are at least as long as Premium waits in the periods that matter: 43 of 240 periods have a Standard mean wait of 3 minutes or more, against 32 of 240 for Premium. The model reverses this.
- **Evidence (round-8 results, `model_results/round8/outputs.csv`, 2,400 rows).**

  | Mean wait of 3 min or more | Real (240 rows) | Model (2,400 rows) | Model scaled to 240 rows |
  |---|---|---|---|
  | Premium (y1) | 32 (13.3%) | 427 (17.8%) | about 43 |
  | Standard (y2) | 43 (17.9%) | 178 (7.4%) | about 18 |

  The model's Standard waits are truncated by the 2.1-minute rule: a Standard caller is served as soon as one agent frees and that caller has waited 2.1 minutes. The real data show Standard callers waiting 3–5 minutes in many more periods than the model does.
- **What the rule should be.** The real system's Standard waits are longer than the 2.1-minute rule implies, but the six real decisions in the day-1 window (Standard callers at 2.4–4.6 minutes taken ahead of waiting Premium callers at 1.7–7.4 minutes) still favour a low threshold. The two facts are not consistent with a single threshold. I cannot determine the cause by reading: candidates are a Standard threshold that is higher for some periods, a Premium override that is too low, or a service-time mismatch that changes how often agents are free. Please re-derive the Standard and Premium rules from the whole of `data/events.csv` by counting, for each start event, which waiting callers were available and which class was chosen, and then check the period-level wait split against this table.

## What I checked

- **Premium override at 8 minutes.** The real cases in the day-1 window are consistent with it: Premium 103 (8.34 min) ahead of Standard 106 (2.51 min) at 156.07; Premium 70 (8.55) ahead of Standard 78 (0.25) at 129.27; Premium 76 (7.41) behind Standard 79 (4.31) at 133.62. **Consistent with the cases I checked.** The model's Premium period means of 8 minutes or more (3 rows: 8.76, 8.40, 8.34) are not clearly in conflict with the data: the real data has none, but with 240 real periods, 3 in 2,400 model rows would predict about 0.3 real periods, so this is not significant on its own.
- **Starts and departures.** 48,960 `start` and 48,759 `depart` events over 150 run-days (about 326 starts per run-day; real about 324). The difference is calls in service at day end. **Consistent.**
- **Arrivals.** Premium 19,945 and Standard 29,027 `arrive` events over 150 run-days (about 133 and 194 per day). Standard including balks: 31,477 (about 210 per day, real 210). **Consistent** with the fitted rates.
- **Balks.** Standard 2,450 of 31,477 calls (7.8%; real 8.4%). Premium 26 of 19,971 (0.13%; real 0.2%). **Consistent.**
- **Wait tails for both classes at 5 minutes or more.** Model: 138 of 2,400 Premium rows (5.8%); real 12 of 240 (5.0%). **Consistent.**
- **Output completeness.** No blank rows in `outputs.csv`. **Correct.**
- **Balk, dispatch and FIFO code.** `_BALK_THRESHOLD = {'P': 8, 'S': 5}`; agents 1–3 in order; oldest Premium and oldest Standard within class. **Correct as written.**
- **Still open (carried from rounds 1–4).** `fit.py` still reads `history.jsonl`, which is not in `data/`. The per-period rates in `params.json` agree with the data totals I checked, but the lognormal `mu` (0.99662) and `sigma` (0.52986) have not been verified, and the parameters cannot be regenerated from the folder.
- **Missing reports.** `reports/` contains reports for rounds 1–4 only, and `model_results/` has no folders for rounds 5–7. I reviewed round 8 on its own and did not compare it with those rounds.

VERDICT: PROBLEMS FOUND
