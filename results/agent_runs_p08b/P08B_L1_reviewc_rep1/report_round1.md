# Review of round 1

## Problems found

### 1. Agents never become free again after a call ends (`model/sim/simulator.py`, lines 166–172)

**What the model does.** When a call ends, the event loop sets `busy[dep_k]['depart'] = float('inf')` (line 169) but leaves `busy[dep_k]` set to the finished job. Dispatch skips any agent with `busy[k] is not None` (line 133). So an agent that has finished one call is treated as busy for the rest of the day. Each period the carried-over state (lines 211–216) also reconstructs the finished caller as still in service, so the "depart" is replayed at the period start (`depart = max(svc_start + total, t_start)`, line 70). The agent is still never freed.

**What the real system does.** When a call ends, the agent is free and is offered the next caller straight away (the documents' dispatch rule; real data: e.g. day 1 at 16.47 min agent 1 ends a call, and the queue is served from then on).

**Evidence.**
- `model_results/round1/events.csv`, run 1, day 1: agent 1 starts a call only at 1.88 min (row `1,1,1.878395,start,1,1,`). It departs at 4.17 min (row `1,1,4.168278,depart,1,1,`). It never starts another call that day.
- Agents 2 and 3 depart at 7.09 and 7.14 min. Caller 7 arrives at 9.27 min (row `1,1,9.273806,arrive,7,,P`) with no `start`, although agents 2 and 3 have been free since 7.14 min and agent 1 is free too. Caller 7 should start at once.
- At the period boundary (30.0 min) the events show `depart` for agents 1, 2 and 3 (rows 28–30), i.e. the stale callers replayed from the carried state.
- Totals over 10 runs × 15 days: 450 `start` rows and 1,650 `arrive` rows, against 49,608 `balk` rows. Real data over 15 days: 4,858 `start` rows (about 324 per day) and 4,859 admitted arrivals, with 270 balks. The model serves about 3 callers per day where the real centre serves about 324.
- `outputs.csv`, run 1, day 1: periods 1–15 have `y1`, `y2` blank (no starts) and `y3 = y4 = 1.0` (every call balks). Roughly 2,200 of the 2,400 period rows across the 10 runs have `y3 = y4 = 1.0`. Real `y3` is 0 in nearly every period, and real balks are 4 of 1,978 Premium calls (0.2%) and 266 of 3,151 Standard calls (8.4%). The model's balk shares are far from these.

**What the rule should be.** When an agent's call ends, the agent becomes free: set `busy[dep_k] = None` (not `depart = inf`) and then offer callers to the free agents as the event loop does now. The state carried to the next period must contain only callers still in service. A caller whose service has ended must not be reconstructed as in service.

## What I checked

- **Balk thresholds** (`simulator.py` line 179): balk when `len(queue) >= 8` for Premium and `>= 5` for Standard. This matches `documents/user_prompt.md` (balk if 8 or more Premium, 5 or more Standard waiting).
- **Dispatch order** (lines 130–149): agents are offered in order 1, 2, 3, and each free agent takes one caller. This matches the documents.
- **Choice of caller** (lines 135–145): rule 1 takes the Standard caller who has waited longest once that wait is at least 5 minutes (`_STANDARD_PATIENCE = 5.0`); otherwise rule 2 takes the Premium caller who has waited longest; otherwise rule 3 takes the Standard caller who has waited longest. This matches the documents. Ties are broken by arrival time then id, which is consistent.
- **Event order** (lines 156–189): departures are processed before arrivals at the same time, and dispatch runs after each event. This is consistent with the documents.
- **Arrival model** (lines 87–100): independent Poisson processes per class, with exponential inter-arrival times and the rates in `params.json`. The rates match the data: `lambda_P = 1978 / (15 × 480)` and `lambda_S = 3151 / (15 × 480)`, where 1,978 and 3,151 are the total Premium and Standard calls in `data/events.csv` (admitted arrivals plus balks: 1,974 + 4 and 2,885 + 266).
- **Service model** (lines 22–35, 113): lognormal, one distribution for all callers and agents, as the documents say. `n_service = 4858` equals the number of `start` rows in `data/events.csv`.
- **Fit code** (`model/sim/fit.py`): the counts and rates it computes agree with the `data/events.csv` totals. `mu` and `sigma` are not checked: I could not compute the log-service mean and standard deviation by reading.
- **Not checked**: the data-derived service parameters (`mu`, `sigma`), the real-data behaviour of rule 1 vs rule 2, and any time-of-day effects in the real data. These need calculations I cannot run.

**Note (not a model-logic problem).** `fit.py` reads `data/history.jsonl`, which is not in `data/` (it has `events.csv` only). So `fit.py` cannot be re-run on the data folder as given. The values in `params.json` do match the `data/events.csv` counts, so they appear to have been produced from the same data; I could not confirm how.

VERDICT: PROBLEMS FOUND
