# Task: build a simulation model of a help desk

You are a simulation modeler. Build a discrete-event simulation model of the help desk described below, using the historical data in `data/`. Write the model in `sim/`.

## Rules

- Work **only inside this folder**: `C:\TwinAutoRuns\P09_L1_replay2_rep2\builder`. Do not open, list, search or run anything outside it, for any reason. This includes the parent folder and any sibling folders.
- Put scratch files and test scripts in `tmp/`.
- Use Python with the standard library, numpy, scipy and pandas. Do not install packages.
- In every message you send, list the files you read since your previous message.
- The **System description is authoritative**. It is written by a separate **collector** agent and tells you what to build: the logic and, under *Input models*, the distribution family to use for each stochastic component. Implement the logic exactly as written (queue discipline, rules for which agent serves, thresholds), and use exactly the distribution families it names. Do not infer, estimate or correct any part of the logic, and do not choose other distribution families, from `data/history.jsonl` or `data/events.csv`, even if the data seems to disagree with it.
- Use the data only to estimate the parameters of the distributions named under *Input models*. Do not use the event log to check or reconstruct the logic (queue lengths, waits, rules for which agent serves).
- Ignore any scripts in `tmp/`.
- **First build** (no `sim/simulator.py` yet): build the model from the System description.
- **Rebuild** (`sim/` holds your model of the previous version): read this `CLAUDE.md` from disk, then the subsection `### Changes from the previous version` of the System description. **Change exactly the parts of `sim/fit.py` and `sim/simulator.py` that those lines concern, and nothing else.** Do not rewrite or restructure the rest of the code. If that subsection says `None`, change nothing and say so.

## Your job, and what is not your job

You build the model and make it **record what it does** (see *Interface*). It is tested separately. **Do not validate the model yourself.** In particular, do not:

- compare your simulator's outputs (`y1` to `y4`) with the recorded outputs;
- compare the events your simulator records with the recorded events.

Be direct. After building or changing the model:

- run `sim/fit.py` once on `data/` and save `sim/params.json`;
- run `simulate_period` once on one recorded state from `data/history.jsonl`, with `record=True`, to check that it runs and returns `y`, `events` and `state` in the required format.

Do nothing else: no further analysis of the data, no debug or check scripts, no other test runs. Do not change the stated logic to make outputs match the history.

Report what you built and why. Leave judging the model to the validation results.

## System description

### Logic

**Entities and resources.** Callers arrive at the help desk. There are three agents: Agent 1 and Agent 2 always answer the phones. Agent 3 does back-office work and is on the phones only when the rules below put him there; otherwise he is in the back office and takes no calls. There is one waiting queue for callers, with no limit on its length. Callers do not hang up. Each agent serves at most one caller at a time. Service is non-preemptive: once a call starts, it runs to completion with the same agent.

**Queue discipline.** Waiting callers are served first come, first served. The caller who has waited longest is the head of the queue.

**Arrival rule (checked at each caller arrival, at the arrival time).**
1. If at least one of Agent 1 and Agent 2 is free, or Agent 3 is free on the phones, the arriving caller starts service at once with the lowest-numbered free agent on the phones (Agent 1 before Agent 2 before Agent 3). The caller's wait is 0. Nobody joins the queue.
2. Otherwise the arriving caller joins the end of the queue.
3. Only if step 2 happened (the caller joined the queue) and Agent 3 is in the back office: if the number of callers waiting is now 4 or more, Agent 3 joins the phones and immediately takes the caller who has waited longest (the head of the queue). That caller starts service with Agent 3 at that instant. Agent 3 takes one caller only at this moment.
4. If Agent 3 is already on the phones, step 3 does nothing.

**Completion rule (checked at each completion, at the completion time).** When an agent finishes a call, the caller leaves and the agent becomes free. Then:
- If the agent is Agent 1 or Agent 2, and callers are waiting, that agent immediately takes the head of the queue and starts service with that caller. If nobody is waiting, the agent is free on the phones.
- If the agent is Agent 3 (on the phones), and callers are waiting, Agent 3 immediately takes the head of the queue. If nobody is waiting, Agent 3 stays on the phones, free, for 10 minutes from this completion (see *Agent 3's stay on the phones* below).
- The 4-caller threshold of the arrival rule (step 3) is not checked at completions. It is checked only when a caller arrives.

**Agent 3's stay on the phones (timed rule).** Let C be the time at which Agent 3 last finished a call. Agent 3 counts as on the phones, free, from C until C + 10 minutes, provided he finished that call with nobody waiting. During this window:
- an arriving caller who finds Agents 1 and 2 busy is taken by Agent 3 at once (arrival rule, step 1), with wait 0;
- if a caller starts with Agent 3, the window ends at that moment; the window is restarted only by Agent 3's next completion with nobody waiting.

At exactly C + 10 minutes, if Agent 3 has not started a call in the window, he goes back to the back office and is no longer on the phones. This return is a timed event in time order (see *Order of processing*). Agent 3 never waits on the phones with a caller waiting: whenever he is free on the phones and a caller is waiting, he takes the head of the queue at once.

For the simulator: if Agent 3's last completion before t_start is recorded in `today` (`today['agents'][3]['last_completion']`), and it is not `None`, that time is C; if C + 10 is before t_start, Agent 3 is in the back office at t_start. Completions after t_start set C in the usual way.

**Order of processing.** Process events in order of time. Events at the same instant are processed in this order: completions, and Agent 3's return to the back office, before arrivals; among completions at the same instant, Agent 1, then Agent 2, then Agent 3; among arrivals at the same instant, in order of arrival. Each event is fully processed (including any immediate start it causes) before the next one is handled.

**Service times.** The service requirement of each call is drawn from the service distribution of the agent that starts it, as given under *Input models* (each agent has its own distribution), unless it is given as fixed data. A call's service time is fixed when the call starts service.

**Outputs over the window [t_start, t_stop).**
- `y1`: the mean wait (start of service minus arrival time, in minutes) of the calls that start service in the window; a call that starts at its own arrival has wait 0. NaN if no call starts in the window.
- `y2`: of the calls that start service in the window, the share started by Agent 3. NaN if no call starts in the window.
- `y3`: of the calls that start service in the window, the share whose wait is strictly more than 2 minutes. NaN if no call starts in the window.
- `y4`: the time-average number of callers waiting in the queue (not in service) over the window, that is the integral over the window of the queue length, divided by (t_stop − t_start).

### Input models

**1. Arrivals.** The callers form a Poisson process: the number of arrivals in any interval is Poisson with mean equal to the rate times the length of the interval, and arrivals in disjoint intervals are independent. The rate is piecewise constant over the day: each of the 16 half-hour periods (period 0 to 15) has its own constant rate, and the rate is the same for all days. Family: Poisson process with a separate constant rate per period. The builder fits one rate per period from the data. When arrivals are simulated, generate them within [t_start, t_stop) at the rate of the current period, and do not generate arrivals outside the window.

**2. Service times.** Each agent has its own service-time distribution, a lognormal distribution. For agent k (k = 1, 2, 3), the service requirement S of a call that agent k starts is lognormal: ln S is normal with mean mu_k and standard deviation sigma_k. The parameters are the same for all periods and days. Family: lognormal, one distribution per agent (three distributions: agents 1, 2 and 3). The builder fits (mu_k, sigma_k) for each agent k separately, from the service requirements of the calls that agent started in the data.

**3. Remaining service of a call already in service.** For a call in service at t_start whose `total` is given in the state, use that `total`. If `total` is `None`, draw the total requirement from the lognormal distribution of the agent serving the call, conditioned to exceed the elapsed service `e` already received (that is, a total draw from that agent's lognormal, restricted to values greater than e), and the remaining time is that total minus e. Use only the rng for this draw. A call whose total minus elapsed is 0 completes at t_start.

### Changes from the previous version

- Logic, Agent 3 after a completion with nobody waiting: was "goes back to the back office at once"; now he stays on the phones, free, until C + 10 minutes (C = his completion time), and returns to the back office at C + 10 unless a call starts with him first. New paragraph *Agent 3's stay on the phones (timed rule)*; the completion rule bullet for Agent 3 now points to it.
- Order of processing: Agent 3's return to the back office is a timed event, processed before arrivals at the same instant (it is processed with the completions).
- Service times (Logic): the distribution is that of the agent that starts the call (was: the same distribution for all agents).
- Input model 2 (service): was one lognormal for all agents; now one lognormal per agent (agents 1, 2 and 3), each with its own mu and sigma, fitted per agent. The family is unchanged (lognormal).
- Input model 3 (remaining service): the lognormal of the agent serving the call (was: the shared lognormal).

## Data (days 1–15)

- `data/history.jsonl`: one line per 30-minute period (16 periods per day, day starts empty). Fields:
  - `day`, `period` (0–15)
  - `state`: the system state at the start of the period (see the interface below)
  - `arrivals`: arrival times of the callers within the period, in minutes from the period start
  - `service`: `{"1": [...], "2": [...], "3": [...]}`, the service requirements (minutes) of the calls each agent started during the period, in the order that agent started them
  - `starts`: the calls that started service during the period, `[time, agent, wait]`, in order
  - `y1`, `y2`, `y3`, `y4`: the recorded outputs (defined below)
- `data/events.csv`: the event log, with columns `day, period, time, event, customer, agent`. Events are `arrive`, `start`, `depart`; `agent` is 1, 2 or 3 for `start` and `depart`. Customer ids are numbered within each period: arrivals of the period are 0, 1, 2, … in order of arrival; callers already in the system at the period start have negative ids (−1, −2, … for the queue in order of arrival, the earliest first; −100, −101, −102 for the callers with Agent 1, 2 and 3).

## Outputs per period

- `y1`: mean wait (minutes, arrival to start of service) of the calls that **start** service during the period (also those that start at once on arrival, with wait 0), or NaN if none start
- `y2`: of the calls that start service during the period, the share started by **Agent 3**, or NaN if none start
- `y3`: of the calls that start service during the period, the share that waited **more than 2 minutes**, or NaN if none start
- `y4`: the time-average number of callers waiting (in the queue, not in service) during the period

## Interface (required)

**`sim/fit.py`** must define:

```python
def fit(data_dir) -> dict:
    """Estimate the input models from the files in data_dir (same format as data/).
    Return a JSON-serializable dict of parameters."""
```

It must work on any folder with this format, not only `data/`. Save the parameters for your own data in `sim/params.json`.

**`sim/simulator.py`** must define:

```python
def simulate_period(state, period, fixed, rng, params=None,
                    t_start=0.0, t_stop=30.0, record=False) -> dict:
    """Simulate a 30-minute period, or a part of it, and return
    {'y': (y1, y2, y3, y4)}, plus 'events' and 'state' when record=True."""
```

- `params`: a dict returned by `fit()`. If `None`, use the parameters in `sim/params.json`, loaded once at import.
- `state`: the system state at time `t_start`, just before any event at `t_start` is processed: `{'queue': [c, ...], 'servers': [s1, s2, s3], 'today': today, 'ids': ids}`
  - `queue`: the waiting callers in order of arrival (earliest first), each `{'arr': a}`; times are in minutes relative to the **period start**, so they are ≤ `t_start`
  - `s1`, `s2`, `s3`: the three agents, `None` if not serving a call, otherwise `{'arr': a, 'elapsed': e, 'total': s_or_None}`: the caller's arrival time, the service time already received by `t_start`, and the full service requirement. `total` may be `None`; then simulate the remaining service time given the elapsed time. If it is given, use it. A call whose `total − elapsed` is 0 ends at `t_start`
  - `today`: everything recorded since the start of the day up to `t_start`: `clock` = `{day, period, minutes}` with the minutes since the day began; `arrivals` = `[time]`; `starts` = `[time, agent, wait]`; `completions` = `[time, agent, service time]`; `agents` = for each agent `{busy, last_completion}`, whether it is serving a call and the time it last finished a call (`None` if not yet today). Lists are oldest first, all empty at the start of a day; times are in minutes from the period start, negative if before it. It is given, you do not return it: if a rule depends on what happened earlier in the day, use it and add what happens after `t_start` in your own variables. Do not change it
  - `ids` (optional): `{'queue': [id, ...], 'servers': [id_or_None, ...]}`, the customer ids of the waiting callers and of the callers in service. If it is missing, use the ids of `events.csv`: −1, −2, … for the queue, earliest first, and −100, −101, −102 for the agents' callers
- `period`: period of the day, 0–15
- `fixed`: `{'arrivals': list or None, 'service': dict or None}`
  - `arrivals` given: the arrival times in the **whole** period, in minutes from the period start. Use exactly these times instead of simulating arrivals; arrivals before `t_start` are already in `state` and must be skipped. The customer id of an arrival is its position among all arrivals of the period in order of time (0, 1, 2, …), as in `events.csv`
  - `service` given: `{"1": [...], "2": [...], "3": [...]}`, for each agent the service requirements, in order, of the calls that agent **starts** at or after `t_start`; if an agent's list runs out, simulate further ones
  - `None`: simulate that input from your fitted model. If arrivals are simulated, arrivals from `t_start` on are numbered 0, 1, 2, … in order of time
- `rng`: a `numpy.random.Generator`. Use it for **all** randomness
- `t_start`, `t_stop`: simulate from `t_start` and process every event at a time `t` with `t_start ≤ t < t_stop`. Events exactly at `t_start` are processed; events at `t_stop` or later are not. The defaults simulate the whole period
- `y1` to `y4` are computed over `[t_start, t_stop)`, from the calls that start service in that window (`y4` over the window's length)
- `record=True`: also return
  - `'events'`: a list of every event processed, in processing order, each as a tuple `(time, event, customer, agent)` with `event` one of `'arrive'`, `'start'`, `'depart'`, `customer` the customer id, and `agent` 1, 2 or 3 for `'start'` and `'depart'` and `None` otherwise. Times are relative to the period start, as in `events.csv`
  - `'state'`: the state at `t_stop` (after every event before `t_stop`), in the same format as the input `state` including `'ids'` but without `'today'`, with the queue in order of arrival, `elapsed` measured up to `t_stop` and `total` filled in for every call in service

The simulator must not read files at call time beyond what it loads once at import (for example `sim/params.json`). It must not read `data/` at call time.

## How you will work

You work in rounds. When you have a version ready, end your message with a line `READY FOR REVIEW` and a short summary of what you built or changed.

After each `READY FOR REVIEW`, your simulator is tested. **The results go to the collector, not to you.** The collector decides whether the System description needs to change. When it has changed, you will be asked to build again; read this file from disk and update your model to match the new description.
