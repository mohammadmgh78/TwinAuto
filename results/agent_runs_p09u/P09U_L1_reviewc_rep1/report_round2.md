# Review of round 2

## Problems found

### 1. Agent 3 takes far too many calls (about 64% more starts than the real help desk)

- **What the model does:** round 2 adds a 10-minute window (`WINDOW_MINUTES`, `inside_window`, `dispatch`, lines 158–177). If Agent 3 is free and within 10 minutes after the end of its last call, it takes a caller when exactly one caller is waiting. Each call it serves opens a new window, so during busy spells Agent 3 can keep taking calls from the queue.
- **What the real system does:** Agent 3 takes a new call only when 4 or more are waiting, or right after its own call when someone is waiting (the document's rule). The real log shows Agent 3 also taking a lone arriving caller soon after its last call (see the checks below). But the total number of such starts is much lower than in the model.
- **Evidence (totals over 15 days; model figures are per run, i.e. over 10 runs ÷ 10):**

  | | Real | Model round 2 | Model round 1 (for comparison) |
  |---|---|---|---|
  | Starts by Agent 3 | 496 (12.6%) | 813 (20.6%) | 504 (12.8%) |
  | Starts by Agent 1 | 1849 | 1669 | — |
  | Starts by Agent 2 | 1599 | 1461 | — |
  | Agent 3 starts directly after an arrival line (same-time arrival, lone-start) | 152 (upper bound) | 284 | 0 |

  Round 1 had the same threshold rule and no window, and matched the real Agent 3 count. Round 2 adds only the window and the per-period arrival rates (and the wait fix, which does not change who is dispatched). I checked that the per-period rates reproduce the real arrival counts, so the excess is not from them. The window is the prime suspect.
- **Day-level example:** real day 1 has 32 Agent 3 starts. Run 1 of the model has 68 on day 1 (`model_results/round2/events.csv`, first Agent 3 start at 74.05).
- **Why I have not pinned the cause to one line:** the window's own length is supported by the real data. In day 1, lone arrivals within 9 min of Agent 3's last call end were taken by Agent 3 in every case I checked (gaps of 0.4, 3.7, 3.8, 4.8, 6.2, 7.0, 7.9 and 8.9 min; the 0.36-min case at 128.41 is a chained window). One case 20.4 min after Agent 3's last call (caller 120 at 236.17) was not taken. So the 10-minute length is not contradicted, and I cannot show from reading alone which part of the window logic produces the surplus.
- **What the rule should be:** the window rule must reproduce about 496 Agent 3 starts and about 150 arrival-direct starts per 15 days, not about 813 and 284. The collector should test it on the real log: for each real Agent 3 call end with no one waiting, count the lone arrivals in the following minutes that found Agents 1 and 2 busy, and how many of them Agent 3 took. Compare this with the same count from the model. The window should be narrowed to match that count (for example by a shorter length, or by not re-opening the window after each call). Until the count matches, the description should not treat the 10-minute window as established.

## What I checked

- **Wait fix:** `start()` (lines 146–156) no longer resets the queue times of waiting callers. Each caller's wait is its start time minus its arrival time. Correct. Waits are not logged in events, so I did not check a wait value numerically.
- **Dispatch order and the threshold:** agents are offered callers in the order 1, 2, 3 (lines 167–177). Agent 3 still starts at 4 or more waiting. Verified in the log: at 74.05 (run 1, day 1) caller 32 starts on Agent 3 with callers 32–35 waiting.
- **Agent 3 after its own call with someone waiting:** it takes the head of the queue (lines 190–194). Consistent with the document.
- **Per-period arrival rates:** `params.json` has 16 rates, each equal to (arrivals in that period over 15 days) ÷ 450 minutes. Period 0: 150 real arrivals in 0–30 min, rate 0.3333 (matches). Period 15: 151 real arrivals in 450–480 min, rate 0.3356 (matches). The 16 counts sum to 3,945, the real total. The round-2 model has 3,947 arrivals per run, close to the real 3,945.
- **Volumes:** the round-2 model has 3,943 starts per run, against 3,944 real.
- **Service family:** lognormal for all agents, unchanged. The parameters (mu = 1.0580, sigma = 0.5273) are unchanged from round 1 and were not re-checked; `fit.py` still reads `data/history.jsonl`, which is not in `data/`.
- **Window checks in the real log (day 1):** every Agent 3 call that ended with no one waiting was followed by Agent 3 taking the next lone arrival within 9 min (examples: caller 62 at 128.41, 0.36 min after caller 57 ended; caller 127 at 251.70, 7.0 min after caller 121; caller 155 at 303.88, 8.9 min after caller 149). One counter-example at 20.4 min was not taken (caller 120 at 236.17).
- **Not checked:**
  - The model's code never starts Agent 3 with 2 or 3 callers waiting while it is inside the window (only exactly 1 is taken). The real log does not contain a clear case of this, so I cannot say whether the rule is right.
  - The runner that passes `last_completion` between periods is not in `model/sim/`, so I could not check that the window carries over correctly across the 30-minute periods.
  - Per-period y1–y4 values were not compared in full against the real `outputs.csv`.

VERDICT: PROBLEMS FOUND
