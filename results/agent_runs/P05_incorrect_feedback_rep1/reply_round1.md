Files read since my previous message: `TASK.md`, `data/history.jsonl` (through analysis scripts in `tmp/`), and `sim/simulator.py`.

## Round 1

The historical data contradict the manager's description in several places, so the model departs from it in these ways:

| Item | Manager said | What the data show → what the model does |
|---|---|---|
| Hang-ups | Nobody hangs up | About 650 callers leave without service. **Only Standard callers leave**: every late-arriving Premium caller is still present at the next period's start. Modelled as exponential patience for Standard callers only. The mean (about 14.8 min) is set so that simulated abandonments match the observed count (customers in queue + arrivals − service starts − next period's queue). |
| Agents | 3 agents all day | **Agent 2 is on a scheduled break.** It is never busy at the start of periods 6 and 7, even though customers are waiting, and service starts drop in periods 5–6. Modelled as: Agent 2 finishes its current call, then takes no new call between minutes 150 and 210. |
| Service | Lognormal, mean about 3 min, same for both classes | Lognormal, and the same for both classes, but it **depends on the agent**: Agents 1 and 2 average about 3.7 min, Agent 3 about 5.8 min. Estimated from the calls in progress at period starts, corrected for the fact that long calls are more likely to be caught in progress. |
| Selection rule | Longest-waiting Standard if it has waited ≥ 3 min, otherwise Premium first | Premium callers are always taken oldest first. Standard callers are **not**: newer Standards are often taken ahead of older ones who are still waiting. The best-fitting version: Standard callers are ordered by the time they would hang up, and the 3-minute check applies to the first of them (Agents 1 and 2). Rebuilding several light-traffic periods call by call shows **Agent 3 takes a Premium caller even when a Standard has waited more than 3 minutes.** |
| Arrivals | Rates vary over the day | Poisson, with a separate rate per class and per half-hour period. |

**Main uncertainty:** the selection logic. Ordering Standard callers by hang-up time is my inference; it fits the data better than first-come-first-served, LIFO, random order, larger cutoffs or plain global first-come-first-served, but it is not proven. In my own approximate check (100-run percentiles, all seven configurations), y1 is well calibrated. **y2 still shows some misfit**: the model under-predicts Standard waits, most clearly in period 7 and in periods 12–15.

**Files:**
- `sim/fit.py`: `fit(data_dir)` estimates arrival rates, per-agent service, the break window and the patience mean.
- `sim/params.json`: the fitted parameters for `data/`.
- `sim/simulator.py`: `simulate_period(...)`, an event-driven model of one 30-minute period.

READY FOR REVIEW
Summary: built the simulator with Standard-only abandonment (exponential patience calibrated to the observed customer balance), Agent 2's break (minutes 150–210), per-agent lognormal service (Agent 3 slower), Premium first-come-first-served, Standard callers ordered by hang-up time with the 3-minute check for Agents 1 and 2, and strict Premium priority for Agent 3.