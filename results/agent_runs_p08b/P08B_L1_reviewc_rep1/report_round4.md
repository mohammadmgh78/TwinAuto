# Review of round 4

## Problems found

### 1. The Standard-before-Premium dispatch rule is still the documented one, and the real centre does not follow it (`model/sim/simulator.py`, `dispatch`, lines 136–146; unchanged since round 3)

**What the model does.** The code is unchanged from round 3. A free agent takes the longest-waiting Standard caller only if that caller has waited at least 5 minutes (`_STANDARD_PATIENCE = 5.0`, line 139). Otherwise it takes the longest-waiting Premium caller. Premium callers therefore always go before Standard callers who have waited less than 5 minutes.

**What the real system does.** The real centre starts Standard callers with waits under 5 minutes while Premium callers are waiting. These are the cases from round 3, still in `data/events.csv`:

| Day | Time (min) | Agent | Standard caller started (arrived; wait) | Premium caller still waiting (arrived) |
|---|---|---|---|---|
| 4 | 324.36 | 1 | 227 (321.55; 2.80) | 230 (323.19; started 331.82) |
| 4 | 325.58 | 1 | 228 (322.49; 3.09) | 230 |
| 4 | 327.13 | 1 | 233 (324.36; 2.77) | 230 (wait 3.94) |
| 4 | 330.78 | 1 | 238 (328.43; 2.35) | 230 (wait 7.59) |
| 1 | 318.37 | 2 | 213 (314.29; 4.08) | 212 (313.87; started 319.13) |

No fixed Standard threshold fits all the real cases. Standard 212 (day 4, 314.95, wait 4.34) was passed over for Premium 217, while Standard 213 (day 1, 318.37, wait 4.08) was started ahead of Premium 212. So the real rule is not "Standard first once it has waited T minutes".

**Evidence in the round-4 results** (`model_results/round4/outputs.csv`, 10 runs × 15 days; real `data/outputs.csv`, 15 days):
- Period rows with Premium mean wait `y1` ≥ 3 min: real 32 of 240 (13%); round 4 model 181 of 2,400 (7.5%). Round 3 was 173 of 2,400 (7%). The gap is unchanged.
- Period rows with Standard mean wait `y2` ≥ 3 min: real 43 of 240 (18%); round 4 model 478 of 2,400 (20%). Round 3 was 474. The gap is unchanged.

The model's Premium tail is still too thin, which is the effect expected from the rule in the model.

**What the rule should be.** The collector should determine from the real `start` rows which Standard callers the centre starts ahead of waiting Premium callers, and under what conditions. The model's dispatch should then follow that rule. A larger sample of starts with a Premium caller waiting should be checked before the rule is fixed, because the cases above do not fit any single threshold.

### 2. `fit.py` cannot run on the data as given, and its service-time code is wrong for it (`model/sim/fit.py`, lines 20–23, 30, 42, 57)

**What the code does.** `_service_times` reads `events.csv` and computes each service time as `time + 30 * period − start`, using a `period` column (line 30). It also reads `history.jsonl` for the arrivals (line 42), which is still not in `data/`.

**What the data are.** `data/events.csv` has the columns `day, time, event, id, server, cls` and no `period` column (CLAUDE.md). `time` is already minutes from the start of the day; the real data show times up to about 480 (for example day 1 at 403.8 min). So the code would fail with a `KeyError` on the first `start` row, and if it ran, adding `30 × period` would shift the times.

**Evidence.** Round 4 `params.json` gives `mu = 0.9957861965676214`, `sigma = 0.5294573364293421` and `n_service = 4843`. The number 4,843 equals the number of `depart` rows in `data/events.csv`, so the fit used only calls with a `depart` row. There are 4,858 `start` rows, so 15 calls (about 0.3%) are dropped. These are calls still in service when the day ended (right-censored), which tend to be the long calls. Dropping them lowers the estimate of `mu` and `sigma` a little. I cannot verify the new `mu` and `sigma` by reading; the parameters in `params.json` are not reproducible from `fit.py` as written.

**What the rule should be.** Use `time` directly, with no `period` term, and read the period from `time // 30` if needed. Keep the censored calls (use their observed time in service as a lower bound) or state why dropping them is acceptable. Regenerate `params.json` with the fixed script and report the result.

## What I checked

- **Arrival rates** (`params.json` `lambda_P`/`lambda_S`): unchanged from round 3 and still match the real per-period counts I checked (202 Premium in period 4, 61 in period 15, 75 in period 0). Total calls in the model over 150 run-days: 51,446 (343 per day, real 342.1).
- **Starts and balks**: model starts 48,917 over 150 run-days (326 per day; real 324). Standard balks 2,494 (16.6 per day; real 17.7). Premium balks 22 (0.15 per day; real 0.27). These are close to the real totals; the Premium balk count is lower but within Poisson noise for 22 against about 40 expected (Poisson p well below 0.05). It is the same low Premium balk count as in round 3, and I note it for the next round.
- **Service parameters**: changed only slightly from round 3 (`mu` 0.99662 → 0.99579, `sigma` 0.52986 → 0.52946). Not verified, for the reason in problem 2.
- **Balk threshold and dispatch rules 2 and 3**: match the documents and the code (`simulator.py` lines 139–146, 180).
- **Blank outputs**: 7 period rows in round 4 have a blank `y1` or `y3` (no Premium calls in that period, expected from Poisson with these rates). The real outputs have no blanks; I accept this as consistent.
- **Not checked**: period-by-period agreement of `y1`–`y4` for all 2,400 model rows (I compared tails and totals only), and the service parameters themselves.

VERDICT: PROBLEMS FOUND
