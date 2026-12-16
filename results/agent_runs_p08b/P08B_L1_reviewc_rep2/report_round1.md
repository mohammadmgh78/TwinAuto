# Round 1 review

## Problems found

### 1. An agent is never freed when its call ends, so after its first call of each day it takes no more callers

**What the model does.** In the event loop, when a call ends the code sets `busy[dep_k]['depart'] = inf` (`model/sim/simulator.py:168-169`) but leaves `busy[dep_k]` holding the finished job. `dispatch` skips every agent with `busy[k] is not None` (`simulator.py:133`), so an agent that has finished a call is never offered the queue again in that period. At the end of the period the finished jobs are written to the carried state (`simulator.py:198-210`), and at the start of the next period they come back as busy agents whose call "ends" at the period boundary. That is why the events show `depart` for the same three agents at 30.0, 60.0, 90.0, and so on, with no `start` after any of them.

**What the real system does.** An agent who finishes a call is free at once. Whenever something happens, free agents are offered callers in the order Agent 1, 2, 3 under the three priority rules in `documents/user_prompt.md`. In the real log there are 4,858 `start` events over 15 days, about 324 per day.

**Evidence.**
- `model_results/round1/events.csv`: there are 450 `start` events across 10 runs × 15 days, which is exactly 3 per day-run. Those are the first three arrivals of each day, all served before any agent was busy. Every later caller queues and never starts.
- Run 1, day 1 (`model_results/round1/events.csv`):
  - Caller 4 (S) arrives at 3.72 while all agents are busy.
  - Agent 1 finishes caller 1 at 4.17. The queue is {4 (S, waited 0.45 min)}, so rule 3 says caller 4 starts on Agent 1 at 4.17. The model logs no start.
  - Agent 3 finishes at 7.09 with queue {4 (S, waited 3.4 min), 5 (P), 6 (P)}. Rule 2 (Premium first, since S 4 has waited less than 5 min) says P5 starts on Agent 3 at 7.09. The model logs no start. The same happens for Agent 2 at 7.14.
- Duplicate departures: caller 1 departs at 4.17 (event row for run 1 day 1) and again at 30.00. Callers 2 and 3 show the same double departure.
- Consequence: the queue fills with callers who never get served. From 22.54 on, every arrival balks (Premium at 8 waiting, Standard at 5). In `model_results/round1/outputs.csv`, 2,227 of the 2,250 rows for periods 1–15 (all 10 runs) have y1 and y2 empty and y3 = y4 = 1.0.
- Real data (`data/outputs.csv`): Premium balks 4 of 1,978 calls and Standard balks 266 of 3,151 calls. Real waits are non-empty in almost every period; for example, day 1 period 4 has y1 = 6.99 and y2 = 3.85 min.

**What the rule should be.** When a call ends, set that agent's `busy[k]` to `None` and record the `depart` event once, then dispatch so the freed agent is offered the queue under the rules in order (rules 1–3 and the Agent 1, 2, 3 order). At a period boundary, carry over only calls still in service (depart time after `t_stop`), and do not carry finished calls as busy. The same calls must not produce a second `depart`.

## What I checked

- **Arrivals.** The real log has 1,974 Premium arrivals plus 4 Premium balks = 1,978 calls, and 2,885 Standard arrivals plus 266 Standard balks = 3,151 calls. These match `params.json` (`n_calls`), and the rates `lambda_P = 1978/(15·480)` and `lambda_S = 3151/(15·480)` match the fit described in `user_prompt.md`. The generator (`simulator.py:87-101`) draws exponential inter-arrival times per class, which is a Poisson process with one rate per class. I did not test the Poisson assumption itself. The model's arrival counts per day look right (about 132 Premium and 210 Standard per day in both).
- **Balk rule.** Premium balks at 8 or more waiting and Standard at 5 or more (`simulator.py:14`, checked at `:179`). This matches `user_prompt.md`. I checked it in the code; I could not confirm it against real queue lengths.
- **Priority rule.** Rule 1 (Standard waited at least 5 min, `simulator.py:138`), rule 2 (longest-waiting Premium, `:141-143`), and rule 3 (longest-waiting Standard, `:145`) match `user_prompt.md`. Agents are offered callers in the order 1, 2, 3 (`:132`). Ties are broken by arrival time then id. This rule is correct in the code, but it cannot take effect in round 1 because of problem 1.
- **Service.** Service is one lognormal for all callers and agents (`simulator.py:113`). The conditional draw for calls already in progress (`:22-35`) correctly samples T given T > elapsed. This matches `user_prompt.md`.
- **Parameters not verified.** `params.json` gives `mu = 0.99662` and `sigma = 0.52986`. `fit.py` reads `data/history.jsonl`, which is not in `data/`, which holds only `events.csv` and `outputs.csv`. So these parameters cannot be reproduced from `data/` as laid out, and I could not check the fitted service distribution against the real service times by reading. The real `start` count (4,858) matches `n_service` in `params.json`.
- **Structure.** 16 periods of 30 minutes (480 minutes per day) matches the data.
- **Not run.** I could not run the model. Problem 1 is established by reading the code and the events log, and it accounts for the round-1 outputs. What the model produces after the fix is untested.

VERDICT: PROBLEMS FOUND
