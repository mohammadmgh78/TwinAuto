# Review of round 3

## Problems found

### 1. Agent 3 still takes far too many calls (about 64% more starts than the real help desk); the round-3 change does not address it

- **What the model does:** round 3 keeps the 10-minute window from round 2 and restricts it to an arrival that finds the queue empty (`dispatch`, `arrival_on_empty`, lines 162–179; `run`, lines 199–205). Agent 3 is free and within 10 minutes after its last call end, so it takes that lone arriving caller. Each call Agent 3 serves opens a new window.
- **What the real system does:** Agent 3 takes a call only when 4 or more are waiting, or right after its own call when someone is waiting. The real log shows a lone caller taken soon after an Agent 3 call in several cases, but the total is much lower than the model's.
- **Evidence (totals over 15 days; model figures are per run, i.e. over 10 runs ÷ 10):**

  | | Real | Model round 3 | Model round 1 (threshold only) |
  |---|---|---|---|
  | Starts by Agent 3 | 496 (12.6%) | 813 (20.6%) | 504 (12.8%) |
  | Starts by Agent 1 | 1849 | 1669 | — |
  | Starts by Agent 2 | 1599 | 1461 | — |
  | Agent 3 starts directly after an arrival line (upper bound for immediate starts) | 152 | 284 | 0 |

  The round-3 counts are the same as round 2 to the unit (8,130 Agent 3 starts over 10 runs; 39,470 arrivals; 16,691 Agent 1 starts; 14,611 Agent 2 starts; 2,843 arrival-then-Agent-3 starts). The `outputs.csv` file is identical to round 2's where I checked it (run 10, day 15, all 16 periods, and run 1, day 1, periods 0–4).
- **Why the round-3 change is inert:** in round 2 the window fired on any dispatch that left exactly one caller waiting. Round 3 fires only on an arrival onto an empty queue. The two agree in every state the model can reach. While Agent 3 is free inside its window, the queue is always empty: any arrival onto that empty queue starts on Agent 3 at once, and Agent 3 cannot become free with a waiting caller, because at its own departure it takes the queue head. So the change to `arrival_on_empty` does not alter any outcome, and the identical outputs are what the code should produce.
- **Round 1 comparison:** round 1 had the same threshold rule and no window, and matched the real Agent 3 count (504 against 496). The excess that appears in rounds 2 and 3 comes from the window, not from the per-period arrival rates (those reproduce the real counts, checked in round 2) and not from the wait fix (which does not change dispatch).
- **What the rule should be:** the window as written (10 minutes after each Agent 3 call, taking every lone arrival) produces about twice as many direct Agent 3 starts as the real log. Reading alone does not show which part is wrong: the 10-minute length is consistent with real cases (gaps of 0.4 to 8.9 min taken; caller 120 at 236.17, 20.4 min after Agent 3's last call, not taken). The collector should measure the real rule from the log before changing the code. For example: for each real Agent 3 call end with no one waiting, count the lone arrivals found in the next few minutes while Agents 1 and 2 are busy, and how many of those Agent 3 took. The model should be changed until it reproduces about 496 Agent 3 starts per 15 days and about 150 arrival-direct starts. Options to test include a shorter window, and a window that is not re-opened by each call.

## What I checked

- **Code change (round 3):** the `arrival_on_empty` condition is equivalent to round 2's condition in every reachable state (argued above). No behavioural change.
- **Output identity:** round-3 events and outputs match round 2 exactly in the totals and in the sampled rows. I cannot tell from reading alone whether round 3 was re-run, but the code gives the same results, so identical output is expected.
- **Per-period arrival rates:** `params.json` is unchanged from round 2: 16 rates equal to the real counts per period over 450 minutes. Period 0 gives 150 (rate 0.3333) and period 15 gives 151 (rate 0.3356), both matching the real log. The total is 3,945.
- **Dispatch order and threshold:** agents are offered callers in the order 1, 2, 3, and Agent 3 starts at 4 or more waiting (`dispatch`, lines 168–179). After its own call with someone waiting, Agent 3 takes the head of the queue (lines 192–196). Both are consistent with the document.
- **Wait fix:** `start()` (lines 144–154) does not reset waiting callers' queue times. Correct.
- **Volumes:** 3,947 arrivals per run against 3,945 real; 3,943 starts per run against 3,944 real.
- **Not checked:**
  - The runner that carries `today['completions']` between periods (the window's `last3_end`) is not in `model/sim/`, so I could not check that the window crosses period boundaries correctly.
  - The service parameters (mu = 1.0580, sigma = 0.5273) are unchanged from round 1 and were not re-checked; `fit.py` still reads `data/history.jsonl`, which is not in `data/`.
  - Per-period y1–y4 values were not compared in full against the real `outputs.csv`.

VERDICT: PROBLEMS FOUND
