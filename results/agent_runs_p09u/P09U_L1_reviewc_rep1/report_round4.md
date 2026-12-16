# Review of round 4

## Problems found

### 1. Agent 3 still takes far too many calls (about 64% more starts than the real help desk); round 4 does not change the results

- **What the model does:** the window rule is the same as in round 3: after each Agent 3 call ends, Agent 3 stays free for 10 minutes and takes a lone arriving caller who finds the queue empty (`dispatch`, lines 178–183; `run`, lines 196–209). Round 4 changes only comments, and the code in `__init__` (lines 82–87) that reads `today['completions']` is the same as in round 3. The comment says the window now uses the day clock and is never reset at a period start, but the code still compares `last3_end` with the period-relative time `t`. I cannot check from `model/sim/` whether the runner converts the completion times to the same scale.
- **What the real system does:** Agent 3 takes a call only when 4 or more are waiting, or right after its own call when someone is waiting (the document's rule). The real log shows a lone caller taken soon after an Agent 3 call in several cases, but the total is far lower than the model's.
- **Evidence (totals over 15 days; model figures are per run, i.e. over 10 runs ÷ 10):**

  | | Real | Model round 4 | Model round 1 (threshold only) |
  |---|---|---|---|
  | Starts by Agent 3 | 496 (12.6%) | 813 (20.6%) | 504 (12.8%) |
  | Starts by Agent 1 | 1849 | 1669 | — |
  | Starts by Agent 2 | 1599 | 1461 | — |
  | Agent 3 starts directly after an arrival line (upper bound for immediate starts) | 152 | 284 | 0 |

  The round-4 totals are the same as rounds 2 and 3 to the unit: 8,130 Agent 3 starts, 16,691 Agent 1 starts, 14,611 Agent 2 starts, 2,843 arrival-then-Agent-3 starts, and 39,470 arrivals over 10 runs. The first 20 rows of `outputs.csv` (run 1, days 1–2) are identical to round 2's.
- **Round 1 comparison:** round 1 had the same threshold rule and no window, and matched the real Agent 3 count (504 against 496). The excess that appears from round 2 onward comes from the window, not from the per-period arrival rates (these reproduce the real counts, checked in round 2) and not from the wait fix (which does not change dispatch).
- **What the rule should be:** the window as implemented (10 minutes after each Agent 3 call, taking every lone arrival that finds the queue empty) produces about 1.6 times the real number of Agent 3 starts and about twice the real number of direct starts. Reading the code does not show which part is wrong: the 10-minute length is consistent with real cases (gaps of 0.4 to 8.9 min taken by Agent 3; caller 120 at 236.17, 20.4 min after Agent 3's last call, not taken). The collector should measure the real rule from the log before changing the code again. For example: for each real Agent 3 call end with no one waiting, count the lone arrivals in the next few minutes while Agents 1 and 2 are busy, and how many of those Agent 3 took. The model should be changed until it reproduces about 496 Agent 3 starts per 15 days and about 150 direct starts. Options to test include a shorter window, and a window that is not re-opened by each call.

## What I checked

- **Code change (round 4):** the window logic is unchanged from round 3. Only comments changed. The round-3 argument still holds: the `arrival_on_empty` condition gives the same behaviour as round 2's condition in every reachable state.
- **Output identity:** round-4 totals and the first 20 output rows match rounds 2 and 3. So the round-4 change has no effect on the results.
- **Scale of the window times (not checked):** `last3_end` is taken from `today['completions']` and compared with the period-relative time `t`. If the runner stores those completion times on the day clock, the window would close at the wrong time in later periods. The round-4 comment says the times "may be negative" on the period scale, so the runner is meant to convert them. The runner is not in `model/sim/`, so I could not confirm it. The model's arrival-then-Agent-3 count (2,843 per 10 runs) shows the window is active across the day, which is consistent with correct conversion, but it does not prove it.
- **Per-period arrival rates:** `params.json` is unchanged: 16 rates equal to the real counts per period over 450 minutes. Period 0 gives 150 (rate 0.3333) and period 15 gives 151 (rate 0.3356), both matching the real log. The total is 3,945.
- **Dispatch order and threshold:** agents are offered callers in the order 1, 2, 3, and Agent 3 starts at 4 or more waiting (`dispatch`, lines 172–183). After its own call with someone waiting, Agent 3 takes the head of the queue (lines 198–202). Both are consistent with the document.
- **Wait fix:** `start()` (lines 148–158) does not reset waiting callers' queue times. Correct.
- **Volumes:** 3,947 arrivals per run against 3,945 real; 3,943 starts per run against 3,944 real.
- **Not checked:**
  - The service parameters (mu = 1.0580, sigma = 0.5273) are unchanged from round 1 and were not re-checked; `fit.py` still reads `data/history.jsonl`, which is not in `data/`.
  - Per-period y1–y4 values were not compared in full against the real `outputs.csv`.

VERDICT: PROBLEMS FOUND
