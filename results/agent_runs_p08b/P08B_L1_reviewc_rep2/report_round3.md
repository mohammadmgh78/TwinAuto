# Round 3 review

## Problems found

### 1. The Standard-caller priority threshold is about 2 minutes in the real system, not 5

**What the model does.** Rule 1 gives the longest-waiting Standard caller priority once that caller has waited at least 5 minutes (`model/sim/simulator.py:15`, `:139`). Otherwise a waiting Premium caller goes first (rule 2), and Standard goes only when no Premium is waiting (rule 3). Round 3 keeps this rule unchanged.

**What the real system does.** In the real log, Standard callers are served ahead of a waiting Premium caller after waiting well under 5 minutes. The real threshold looks like about 2 minutes. The examples are from day 1 of `data/events.csv`:

- **122.39:** agent 1 is freed. The waiting callers are Standard 66 (waited 3.85 min), Standard 67 (2.78), Standard 69 (1.9) and Premium 70 (1.67, arrived 120.72). Standard 66 is served. Under rule 1 with a 5-minute threshold, no Standard caller qualifies, so Premium 70 should be served. Premium 70 is not served until 129.27.
- **124.19:** Standard 67 (waited 4.58 min) is served ahead of Premium 70 (waited 3.47 min). Under a 5-minute threshold, Premium 70 should go first.
- **125.25:** Standard 71 (waited 2.19 min) is served while Premium 70 (waited 4.5 min) is still waiting. Under a 5-minute threshold this is a violation.
- **133.62:** agent 1 is freed. Standard 79 (waited 4.3 min) is served while Premium 76 (waited 7.4 min) is waiting. Under a 5-minute threshold this is a violation.
- **110.66:** the opposite case. Premium 55 (waited 1.96 min) is served ahead of Standard 57 (waited 1.53 min). This is consistent with a threshold above 1.5 min.

So the real data are consistent with a threshold T with 1.5 < T ≤ 2.2 min. That range comes from one day, so the collector should confirm it on all 15 days. The tail counts below point the same way.

**Evidence from the outputs.** The real log has 240 output rows (15 days × 16 periods) and the round-3 model has 2,400 (10 runs × 15 days × 16 periods).

| Statistic | Real (240 rows) | Round-3 model (2,400 rows) |
|---|---|---|
| Premium period mean wait y1 ≥ 3 min | 32 (13%) | 173 (7.2%) |
| Premium period mean wait y1 ≥ 5 min | 12 (5%) | 37 (1.5%) |
| Standard period mean wait y2 ≥ 3 min | 43 (18%) | 474 (19.8%) |
| Standard period mean wait y2 ≥ 5 min | 1 (0.4%) | 109 (4.5%) |

The Standard waits match at the 3-minute level but not at 5 minutes: the model has a long Standard tail that the real system does not have. Premium waits are longer in the real system than in the model, which fits Standard callers being served earlier in the real system. The balk rates fit well (Standard 7.8% in the model against 8.4% real, and the balks by period match), so the issue is in the priority order, not in arrivals.

**What the rule should be.** Set the Standard priority threshold to the value estimated from the full log, currently about 2 minutes (the bracket is 1.5 to 2.2 minutes). Estimate it by checking, for every start in `data/events.csv`, whether a waiting Premium caller was passed over and what the passed-over callers had waited. Then use the estimated threshold in rule 1 (`simulator.py:139`). The documents' 5-minute figure (`documents/user_prompt.md`, point 8) is contradicted by the evidence above. Recording this decision in the description is for the collector.

## What I checked

- **Arrival rates per period.** `model/sim/params.json` has 16 rates per class. Multiplied by 450 (15 days × 30 min), they reproduce the real call counts per period (for example, period 0: 75 Premium + 112 Standard = 187; period 11: 190 + 268 = 458; period 15: 61 + 127 = 188). The period index is applied correctly (`simulator.py:49-50`). The model's per-period balk counts peak in the same periods as the real log (periods 3–5 and 10–12) and are near zero in periods 0–2 and 14–15, so the indexing is not off by one.
- **Totals.** Model: 19,945 Premium and 29,027 Standard arrivals plus 26 and 2,450 balks over 150 day-runs. Real Premium balk share 4 of 1,978 (0.2%); model 26 of 19,971 (0.13%). Real Standard balk share 8.4%; model 7.8%. Model starts are 48,960 over 150 day-runs (326 per day) against 324 per day in the real log.
- **Balks by period.** Real balks per period over 15 days are 0, 0, 4, 22, 72, 17, 7, 0, 0, 10, 49, 55, 29, 5, 0, 0. The model's balks scaled to 15 days are about 0, 0.6, 2.2, 20, 45, 34, 4, 0.2, 0.3, 11, 29, 56, 35, 8, 0.7, 0.3. Peak periods match; period-level differences look like noise in the real counts (which cluster within days).
- **Empty output cells.** Four output rows have an empty y1 or y3 (for example, run 7, day 13, period 14, with no Premium calls). These correspond to periods with no Premium calls and are expected under this output convention.
- **Round-2 fixes still in place.** Agents are freed on departure (`simulator.py:170`), each call departs once, and the balk threshold (8 Premium, 5 Standard, waiting callers only) is unchanged (`simulator.py:14`, `:180`).
- **Parameters.** `fit.py` now fits per-period rates correctly (`n_days × 30` divisor). It still reads `data/history.jsonl`, which is not in `data/`, so the fit cannot be reproduced from the folder as laid out. The service parameters (`mu = 0.99662`, `sigma = 0.52986`) are unchanged from round 1; the mean service of 3.12 min matched a sample of real and model durations in earlier rounds.
- **Not run.** I could not run the model. The threshold estimate rests on the day-1 cases above and on the tail counts; the full-log estimate is still to be done.

VERDICT: PROBLEMS FOUND
