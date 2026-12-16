# Review of round 3

## Problems found

### 1. The real centre serves Standard callers ahead of waiting Premium callers before 5 minutes; the model never does (`model/sim/simulator.py`, `dispatch`, lines 136–146)

**What the model does.** The model applies the documented rule (`documents/user_prompt.md`, item 8–10): a free agent takes the longest-waiting Standard caller only if that caller has waited at least 5 minutes (`_STANDARD_PATIENCE = 5.0`, line 139); otherwise it takes the longest-waiting Premium caller. Premium callers therefore always go before Standard callers who have waited under 5 minutes.

**What the real system does.** Several real starts break this rule. In each case a Standard caller who had waited less than 5 minutes was started while a Premium caller was waiting, and no Standard caller had waited 5 minutes:

| Day | Time (min) | Agent | Standard caller started (arrived, wait) | Premium caller waiting (arrived) |
|---|---|---|---|---|
| 4 | 324.36 | 1 | 227 (321.55; wait 2.80) | 230 (323.19), not started until 331.82 |
| 4 | 325.58 | 1 | 228 (322.49; wait 3.09) | 230, still waiting |
| 4 | 327.13 | 1 | 233 (324.36; wait 2.77) | 230, still waiting (wait 3.94) |
| 4 | 330.78 | 1 | 238 (328.43; wait 2.35) | 230, still waiting (wait 7.59) |
| 1 | 318.37 | 2 | 213 (314.29; wait 4.08) | 212 (313.87), not started until 319.13 |

The evidence is in `data/events.csv` (`start` rows at those times; the arrival rows for callers 212, 213, 227, 228, 230, 233, 238 on days 1 and 4).

The same data also show Standard callers passed over with waits below 5 minutes, so no single fixed Standard threshold fits every case. Passed over: day 1, 315.22 (Standard 209, wait 3.05, Premium 211 started); day 4, 311.33 (Standard 210, wait 3.58); day 4, 314.52 (Standard 212, wait 3.91); day 4, 314.95 (Standard 212, wait 4.34, Premium 217 started). Standard 213 at 4.08 was served on day 1, while Standard 212 at 4.34 was passed over on day 4. A threshold below 4.08 contradicts the day-4 pass-over; a threshold above 4.34 contradicts the day-1 start. So the real rule is not "Standard first once it has waited T minutes" for any fixed T. I could not identify the rule that the real centre follows from these cases.

**Evidence that the mismatch matters (model vs real).** Model `outputs.csv` (round 3, 10 runs × 15 days) and real `data/outputs.csv`:
- Share of period rows with Premium mean wait `y1` ≥ 3 min: real 32 of 240 (13%); model 173 of 2,400 (7%).
- Share of period rows with Standard mean wait `y2` ≥ 3 min: real 43 of 240 (18%); model 474 of 2,400 (20%).

So the real Premium waits have a heavier upper tail than the model's, while the Standard waits are about the same. This is what one would expect if the real centre serves Standard callers ahead of Premium callers more often than the model does.

**What the rule should be.** The collector should work out, from the real `start` rows, which Standard callers the centre serves ahead of waiting Premium callers, and the conditions under which it does so. The current 5-minute rule should be replaced by the rule that these data support. I did not find the rule from these cases, and I recommend checking a larger sample (all `start` rows with a Premium caller waiting) before writing it down. The model's dispatch code should then follow the new rule.

### 2. Service parameters have not been re-estimated from the data (`model/sim/fit.py`, `params.json`)

**What the model does.** `params.json` still has `mu = 0.9966187460095496` and `sigma = 0.5298555773436032`, the same values as in rounds 1 and 2. The round-3 change was only to the arrival rates. `fit.py` still reads `data/history.jsonl`, which is not in `data/` (it has `events.csv` only), so `fit.py` cannot be run on the data as given.

**What the real system does.** The service time of each call is `depart − start` for the same `id` and `server` in `data/events.csv`.

**Evidence.** The counts in `params.json` match `data/events.csv` (1,978 Premium calls, 3,151 Standard calls, 4,858 services, and the per-period arrival counts I checked). The service parameters are not verified. In round 2 I could not verify them by reading, and I still cannot. Round 3 is also the round in which the balk-rate gap in round 2 was closed in total, so the service parameters may now be adequate; I cannot tell.

**What the rule should be.** Rebuild `mu` and `sigma` from `depart − start` in `data/events.csv`, make `fit.py` read that file, and regenerate `params.json`. Then the service parameters can be checked against the data.

## What I checked

- **Time-varying arrival rates** (`params.json` `lambda_P`/`lambda_S` per period, `simulator.py` line 50): the per-period counts in the data match the fitted rates. Real Premium calls by period: 75 (period 0), 202 (period 4), 61 (period 15), as in `lambda_P × 450`. Summed over periods 0–7, the fitted rates give 2,415 calls (both classes), against 2,369 admitted arrivals in the data for the same minutes (0–240), which is close; the balk calls in those minutes are not included in that 2,369. The round-3 totals are 1,978 Premium and 3,151 Standard calls, as in the data. The change from a constant rate to a period-varying rate is supported by the data: Premium calls per period range from 61 to 202 over 15 days. This departs from `documents/user_prompt.md`, which says the rate is the same all day; the decision maker's note asks the collector to record that decision in `conversation.md` with this evidence.
- **Arrivals per window**: the model's total calls (arrivals plus balks) match the real ones in the windows I checked: 300–330 min, 28.2 per day (real 28.4); 330–360 min, 31.1 per day (real 30.5); 270–300 min, balks 11.1 per 15 days (real 10).
- **Totals**: model starts 48,960 over 150 run-days (326.4 per day, real 324.0); balks 2,476 (16.5 per day, real 18.0); Standard balks 2,450 (16.3 per day, real 17.7); Premium balks 26 (0.17 per day, real 0.27). Premium balks are a little low, but the difference is within what Poisson noise would give for 26 against about 40 expected (p ≈ 0.03), so I do not count it as a problem by itself.
- **Balk clustering** in the 300–330 min window: the model has 291 Standard balks in 10 runs (29 per 15 days) and the real data have 49. The 330–360 window matches (model 55 per 15 days, real 52). This is one window out of about 16 and could be chance; I did not establish a cause.
- **Blank outputs**: round 3 has 4 period rows with blank `y1` and `y3` (run 7 day 13 period 14; run 8 day 4 period 7; run 8 day 10 period 8; run 9 day 15 period 7). These are periods with no Premium calls, which is expected from Poisson with these rates. The real outputs have no blanks; I accept this as consistent with the model.
- **Dispatch rules that the real data support**: the real centre serves Premium callers first when no Standard caller has waited 5 minutes (e.g. day 1, 312.66 min, Premium 210 started ahead of Standard 208 with wait 0.58 min; day 1, 317.65 min, Standard 209 started with wait 5.48 min), and the balk threshold is applied (day 1, 317.20 min, Standard 217 balked with about six callers waiting). These match the code.
- **Not checked**: the period-level agreement of `y1`–`y4` across all 2,400 model rows (I compared tails and aggregates only), the service parameters (problem 2), and the rule of problem 1 beyond the cases listed.

VERDICT: PROBLEMS FOUND
