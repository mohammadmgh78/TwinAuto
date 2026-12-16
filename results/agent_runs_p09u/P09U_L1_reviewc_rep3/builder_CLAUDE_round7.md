# Task: build a simulation model of a help desk

You are a simulation modeler. Build a discrete-event simulation model of the help desk described below, using the historical data in `data/`. Write the model in `sim/`.

## Rules

- Work **only inside this folder**: `C:\TwinAutoRuns\P09U_L1_reviewc_rep3\builder`. Do not open, list, search or run anything outside it, for any reason. This includes the parent folder and any sibling folders.
- Put scratch files and test scripts in `tmp/`.
- Use Python with the standard library, numpy, scipy and pandas. Do not install packages.
- In every message you send, list the files you read since your previous message.
- The **System description is authoritative**. It is written by a separate **collector** agent and tells you what to build: the logic and, under *Input models*, the distribution family to use for each stochastic component. Implement the logic exactly as written, and use exactly the distribution families it names. Do not infer, estimate or correct any part of the logic, and do not choose other distribution families, from `data/history.jsonl` or `data/events.csv`, even if the data seems to disagree with it.
- Use the data only to estimate the parameters of the distributions named under *Input models*. Do not use the event log to check or reconstruct the logic.
- Ignore any scripts in `tmp/`.
- **First build** (no `sim/simulator.py` yet): build the model from the System description.
- **Rebuild** (`sim/` holds your model of the previous version): read this `CLAUDE.md` from disk, then the subsection `### Changes from the previous version` of the System description. **Change exactly the parts of `sim/fit.py` and `sim/simulator.py` that those lines concern, and nothing else.** Do not rewrite or restructure the rest of the code. If that subsection says `None`, change nothing and say so.

## Your job, and what is not your job

You build the model and make it **record what it does** (see *Interface*). It is tested separately. **Do not validate the model yourself.** In particular, do not:

- compare your simulator's outputs (`y1` to `y4`) with the recorded outputs;
- compare the events your simulator records with the recorded events.

Be direct. After building or changing the model:

- run `sim/fit.py` once on `data/` and save `sim/params.json`;
- run `simulate_period` once on one recorded state from `data/history.jsonl`, with `record=True`, to check that it runs and returns `y`, `events`, `state` and `inputs` in the required format.

Do nothing else: no further analysis of the data, no debug or check scripts, no other test runs. Do not change the stated logic to make outputs match the history.

Report what you built and why. Leave judging the model to the validation results.

## System description

### Logic

**Entities and queue.** Callers arrive at the help desk, wait in one queue, are served by one of three agents (servers 1, 2 and 3), and leave when the call ends. The queue has no limit on its length, callers never hang up, and the queue is first come, first served: the caller who has waited longest is the head of the queue. A caller's wait is the time from its arrival (the moment it calls) to the start of its own service. The queue is ordered by arrival time, earliest first. Each caller's arrival time is fixed: other callers starting service never change it, and a caller's wait never depends on when any other caller started.

**Agent roles.** Agents 1 and 2 always take calls from the phones. Agent 3 is on the phones while it is serving a call, and also for 10 minutes after one of its calls ends with nobody waiting; at all other times it is in the back office. Precisely: Agent 3 is **on the phones** at time t if it is busy at t, or if it is free and the last call it finished ended less than 10 minutes before t. Otherwise it is in the back office (it is free and the last call it finished ended 10 or more minutes before t, or it has not finished a call today). A call of Agent 3 that ends while callers are waiting is followed at once by the next call, so Agent 3 is then busy, not free. The 10-minute period is a fixed value of the model, not a parameter fitted from the data. At the start of each day Agent 3 is in the back office. Service is non-preemptive: a call that has started is never interrupted or handed to another agent.

**Events.** The model is a discrete-event simulation with three kinds of event: `arrive` (a caller calls), `depart` (a call ends on server 1, 2 or 3), and `start` (a caller begins service on a server). A `start` is never a separate trigger: it happens immediately as the consequence of an `arrive` or `depart` event, or of the starting condition at `t_start`, according to the dispatch rules below.

**Order of processing.** Events are processed one at a time in time order. Events at the same time are processed in this order: first all `depart` events, in order of server 1, then 2, then 3; then all `arrive` events, in order of caller id. After each single event, its effect is applied (for an arrival, the caller joins the tail of the queue; for a depart, the server becomes free and the caller leaves), and then the dispatch rules are applied, before the next event is processed.

**Dispatch rules (applied after every event, and once at `t_start` before the first event).** Repeat the following steps until none of them changes anything:
1. If Agent 1 is free and the queue is not empty, Agent 1 starts service for the head of the queue.
2. If Agent 2 is free and the queue is not empty, Agent 2 starts service for the head of the queue.
3. If Agent 3 is free and 4 or more callers are waiting in the queue, Agent 3 starts service for the head of the queue.
4. Step 4 is checked only at an `arrive` event, and only after steps 1 to 3 have been applied. If the arriving caller is the only caller waiting (the queue was empty before it arrived), and Agent 3 is free and on the phones (see *Agent roles*), Agent 3 starts service for that caller. Step 4 does not apply to a caller who arrives when one or more callers are already waiting: such a caller is taken by Agent 3 only through step 3, that is, when 4 or more callers are waiting, whether or not Agent 3 is on the phones.

**Agent 3 after a call ends.** When a `depart` event occurs on server 3 (Agent 3 finishes a call), the rules are: if the queue is not empty, Agent 3 starts service for the head of the queue at once (it stays on the phones, regardless of how many callers are waiting); if the queue is empty, Agent 3 is free and on the phones for the next 10 minutes, and goes back to the back office when those 10 minutes have passed, unless it starts a call before then. This rule is applied before the dispatch rules above for that event.

**Starting service.** When a caller starts service on server s at time t: its wait is t minus its arrival time (not the time it last joined or was reset in any queue), it leaves the queue, server s is busy with it, its service requirement is the value taken from `fixed['service']` for server s if given, otherwise drawn from the service-time model below, and a `depart` event for it is scheduled at time t plus its service requirement. A caller with a service requirement of 0 departs at time t.

**Callers in service at `t_start`.** Each server that is busy in the given state is serving the caller in its `s1`, `s2` or `s3` entry. Its service requirement is `total` if given; otherwise it is drawn once at `t_start` from the service-time model (see *Input models*), conditioned on the service having lasted `elapsed` already. Its `depart` event is at `t_start + total − elapsed`.

**Agent 3 at `t_start`.** If server 3 is busy in the given state, it is busy. If it is free, let `c` be the last entry of `today['completions']` whose server is 3 (the completion time of the most recent call that ended on server 3 before `t_start`, over all earlier periods of the day; times are relative to the period start, and may be negative). Agent 3 is on the phones at `t_start` when `c` exists and `t_start` is less than the time of `c` plus 10 minutes; otherwise it is in the back office, including when no call has ended on server 3 today. All times in `today` are on the clock of the current period (minutes relative to its start, as for `t_start`), so the value of `c` is used as it is, with no conversion.

**Outputs.** Computed over the window `[t_start, t_stop)`:
- `y1`: the mean of the waits of all callers that start service within the window (including those with wait 0), or NaN if no caller starts service within the window.
- `y2`: the number of callers that start service within the window on Agent 3, divided by the number of callers that start service within the window, or NaN if none starts.
- `y3`: the number of callers that start service within the window with wait strictly greater than 2 minutes, divided by the number of callers that start service within the window, or NaN if none starts.
- `y4`: the time-average number of callers waiting (in the queue, not in service) over the window, that is the integral over `[t_start, t_stop)` of the number of waiting callers, divided by `t_stop − t_start`.

### Input models

1. **Arrivals.** Family: Poisson process with one constant rate for each half-hour period. For period p (p = 0 to 15) the rate is λ_p calls per minute, the same on every day. Fit each λ_p by maximum likelihood: λ_p = (number of arrivals in period p over all days in the data) / (30 × number of days in the data). When `fixed['arrivals']` is None, the arrivals in the window are generated from the Poisson process with rate λ_period, where `period` is the period passed to `simulate_period` (the window lies within that period, so this one rate applies to the whole window): the first arrival time is `t_start` plus an exponential draw with mean 1/λ_period, and later arrivals follow by exponential inter-arrival times with the same mean, all drawn from `rng`. New callers are numbered `next_id + 1`, `next_id + 2`, … in order of arrival time.

2. **Service requirements.** Family: lognormal, with one distribution for all three agents and all periods. Parameters: the mean and the standard deviation of the logarithm of the service requirement, fitted by maximum likelihood to all the service requirements in the data. The maximum-likelihood estimates are used exactly: the mean is the average of the logarithms, and the standard deviation is the square root of the average squared deviation of the logarithms from their mean, dividing by the number of service requirements n (not n − 1). When a caller starts service and no value is given in `fixed['service']`, its service requirement is drawn from this lognormal distribution using `rng`. For a caller already in service at `t_start` with `total` None: draw its full service requirement T from the lognormal distribution conditioned on T being greater than `elapsed` (for `elapsed` 0 this is the unconditioned distribution), using `rng`; its remaining service is T minus `elapsed`.

### Changes from the previous version

- Service requirements (Input models, item 2): the estimator is stated exactly: maximum likelihood, with the standard deviation of the logarithms dividing by n, the number of service requirements. The distribution and the parameters fitted are unchanged.
- Everything else: no change.

## Data (days 1–15)

- `data/history.jsonl`: one line per 30-minute period (16 periods per day; every day starts empty). Fields:
  - `day`, `period` (0–15)
  - `state`: the system state at the start of the period, in the format of the interface below (with `today`)
  - `arrivals`: the callers that arrived in the period, each `{"t": time, "id": id}`, times in minutes from the period start
  - `service`: `{"1": [...], "2": [...], "3": [...]}`, the service requirements (minutes) of the callers each server started in the period, in the order that server started them
  - `starts`: every start of service in the period, in order: `{"t", "server", "id", "wait", "service"}` (`wait`: time since the caller joined that queue; `service`: its service requirement)
  - `y1`, `y2`, `y3`, `y4`: the recorded outputs (defined below)
- `data/events.csv`: the event log, with columns `day, period, time, event, id, server`. Events are `arrive`, `start`, `depart`; `server` is 1, 2 or 3 for `start` and `depart`. Callers are numbered 1, 2, 3, … within each day in order of arrival. Servers: the three agents (servers 1, 2 and 3).

## Outputs per period

- `y1`: mean wait (minutes, from the call to the start of service) of the calls that **start** service in the period (also those that start at once, with wait 0), or NaN if none start
- `y2`: of the calls that start service in the period, the share started by **Agent 3**, or NaN if none start
- `y3`: of the calls that start service in the period, the share that waited **more than 2 minutes**, or NaN if none start
- `y4`: the time-average number of callers waiting (not in service) during the period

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
    {'y': (y1, y2, y3, y4)}, plus 'events', 'state' and 'inputs' when record=True."""
```

- `params`: a dict returned by `fit()`. If `None`, use the parameters in `sim/params.json`, loaded once at import.
- `state`: the system state at time `t_start`, just before any event at `t_start` is processed: `{'next_id': n, 'queue': [caller, ...], 'servers': [s1, s2, s3], 'today': today}`. Servers: the three agents (servers 1, 2 and 3).
  - `next_id`: the number of callers that have arrived so far today. Callers are numbered 1, 2, 3, … in order of arrival within the day
  - the queues (`queue`: the callers waiting for an agent): each waiting caller is `{'id': id, 'arr': a, 'q': q}`, with `arr` its arrival time and `q` the time it joined this queue; times are in minutes relative to the **period start**, so they are ≤ `t_start`. The order of the list carries no rule
  - `s1`, `s2`, `s3`: `None` if the server is free, otherwise the caller it is serving, with the same fields plus `'elapsed'` (the service already received by `t_start`) and `'total'` (the full service requirement). `total` may be `None`; then draw the remaining service time given the elapsed time. If it is given, use it. A caller whose `total − elapsed` is 0 ends at `t_start`
  - `today`: everything recorded since the start of the day up to `t_start`: `clock` = `{day, period, minutes}` with the minutes since the day began; `arrivals` = `[time, id]`; `starts` = `[time, server, id, wait]`; `completions` = `[time, server, id, service time]`; `servers` = for each server `{busy, last_completion}`. Lists are oldest first, all empty at the start of a day; times are in minutes from the period start, negative if before it. It is given, you do not return it: if a rule depends on what happened earlier in the day, work it out from `today` and track what happens after `t_start` in your own variables. Do not change it
- `period`: period of the day, 0–15
- `fixed`: `{'arrivals': list or None, 'service': dict or None}`
  - `arrivals` given: the arrivals of the **whole** period, each `{'t': time, 'id': id}`, times in minutes from the period start. Use exactly these (times and ids) instead of simulating arrivals; arrivals before `t_start` are already in `state` and must be skipped
  - `service` given: `{"1": [...], "2": [...], "3": [...]}`, for each server the service requirements, in order, of the callers that server **starts** at or after `t_start`; if a server's list runs out, draw further ones
  - `None`: simulate that input from your fitted model. New arrivals are numbered `next_id + 1`, `next_id + 2`, … in order of time
- `rng`: a `numpy.random.Generator`. Use it for **all** randomness
- `t_start`, `t_stop`: process every event at a time `t` with `t_start ≤ t < t_stop`. Events exactly at `t_start` are processed, and the rules are applied to the given state at `t_start` itself (a free server that may start a caller at `t_start` does so); events at `t_stop` or later are not. Compare times with a tolerance of 1e-6 minutes. The defaults simulate the whole period
- `y1` to `y4` are computed over `[t_start, t_stop)` (`y4` over the window's length)
- `record=True`: also return
  - `'events'`: a list of every event processed, in processing order, each a tuple `(time, event, id, server)` with `event` one of `'arrive'`, `'start'`, `'depart'`, and `server` 1, 2 or 3 for `'start'` and `'depart'` and `None` for `'arrive'`. Times are relative to the period start. A caller leaves when the call ends.
  - `'state'`: the state at `t_stop` (after every event before `t_stop`), in the same format as the input `state` but without `'today'`: `next_id`, the queues, and the servers with `elapsed` measured up to `t_stop` and `total` filled in
  - `'inputs'`: `{'arrivals': [...], 'service': {"1": [...], "2": [...], "3": [...]}}`: the arrivals processed in the window, in the format of `fixed['arrivals']`, and for each server the service requirements of the callers it started in the window, in order (given or drawn)

The simulator must not read files at call time beyond what it loads once at import (for example `sim/params.json`). It must not read `data/` at call time.

## How you will work

You work in rounds. When you have a version ready, end your message with a line `READY FOR REVIEW` and a short summary of what you built or changed.

After each `READY FOR REVIEW`, your simulator is tested. **The results go to the collector, not to you.** The collector decides whether the System description needs to change. When it has changed, you will be asked to build again; read this file from disk and update your model to match the new description.
