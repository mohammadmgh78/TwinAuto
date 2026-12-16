# Task: build a simulation model of a call centre

You are a simulation modeler. Build a discrete-event simulation model of the call centre described below, using the historical data in `data/`. Write the model in `sim/`.

## Rules

- Work **only inside this folder**: `C:\TwinAutoRuns\P08B_L1_reviewc_rep1\builder`. Do not open, list, search or run anything outside it, for any reason. This includes the parent folder and any sibling folders.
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

**Entities and resources**

- Callers of two classes: Premium (`P`) and Standard (`S`). Each caller has an id (numbered 1, 2, 3, … in order of arrival within the day), a class, and an arrival time (the moment it calls).
- Three agents, numbered 1, 2 and 3. Each agent is either free or serving exactly one caller.
- One waiting queue, with no limit on its length. It holds the callers who have joined and are waiting for an agent. A caller in service is not in the queue.

**Arrivals and balking**

- Premium calls and Standard calls arrive as two independent processes. The rate of each class is constant within each half-hour period, and may differ between the 16 half-hour periods of the day, and it is randomised per period as described in *Input models*, 1.
- When a caller calls, it **balks** if the number of callers in the queue at that instant is at least its threshold: 8 for Premium, 5 for Standard. A balking caller leaves at once, does not join the queue, is not offered an agent, and does not call again. It is recorded as a balk.
- Otherwise the caller joins the queue at its arrival instant (its arrival time and its queue-joining time are the same), and the dispatch rule below is then applied.
- Waiting callers never hang up.

**Service**

- Service is non-preemptive: once a caller starts service it keeps its agent until its service requirement is complete, and then its call ends. The caller then leaves the system and its agent becomes free.
- The service requirement of a caller is drawn when it starts service (see *Input models*), unless a given value is supplied.
- The instant a call ends, its agent becomes free: from that instant the agent holds no caller, and it is offered callers at that same instant (see *Dispatch*). An agent whose call has ended is not busy at any later time, in the same period or in a later period.
- A call that has ended is never in service again. It is not in any server in a state returned by the simulator, and it is not carried into the state of a later period. The state at `t_stop` lists in each server only a caller whose call has not ended before `t_stop`; a call that ends at or after `t_stop` is still in service at `t_stop`, with `elapsed` equal to the service received up to `t_stop` and `total` filled in (so its remaining service is `total − elapsed`, which is 0 if the call ends exactly at `t_stop`).

**Dispatch: which caller an agent takes**

- Dispatch is run after each event (see *When the rules are checked*). It offers the free agents callers in the order 1, 2, 3. A free agent that is offered callers takes one caller, if the queue is not empty, by these rules, checked in order:
  Let `S*` be the Standard caller in the queue who has waited longest (earliest arrival time; ties broken by lower id), if there is one. Let `w` be the current time minus the arrival time of `S*`, and `T` the patience of `S*` (input model 4). Let `k` be the number of Premium callers in the queue.
  1. If `k` = 0 (no Premium caller is waiting), the agent takes `S*`, however long it has waited.
  2. Otherwise, if `S*` exists and `w` ≥ `T` − 1e-6, the agent takes `S*`. Rule 2 is tested for `S*` only: no other Standard caller is taken by rule 2.
  3. Otherwise, the agent takes the Premium caller who has waited longest (earliest arrival time; ties broken by lower id).
- The caller taken starts service at the current instant, on that agent.
- One pass through agents 1, 2, 3 is enough: after it, the queue is empty or all agents are busy.
- A caller who calls when an agent is free therefore starts service at once, on the lowest-numbered free agent.

**When the rules are checked and the order of processing**

- Events are processed one at a time, in order of time. Two kinds of event exist: a call ends (a service completes), and a caller calls (arrives).
- Events at the same instant are processed in this order: first all call ends, in order of agent number (1, 2, 3); then all arrivals, in order of caller id. After each event, dispatch is run (see *Dispatch*) before the next event is processed.
- At the start of the window (`t_start`), before any event there is processed, dispatch is run once on the given state. A call whose remaining service is 0 at `t_start` ends at `t_start` (processed as a call end at that instant).

**Outputs** (for the window `[t_start, t_stop)`)

- `y1`: mean wait (start of service time minus arrival time; 0 if the caller starts at once) of the **Premium** callers who **start** service at a time in the window, including callers who joined before `t_start`. `NaN` if no such caller.
- `y2`: the same, for the **Standard** callers.
- `y3`: of the **Premium** callers who **call** (arrive, including those who balk) at a time in the window, the share who **balked**. `NaN` if no such caller.
- `y4`: the same, for the **Standard** callers.

### Input models

**1. Arrivals (gamma-mixed Poisson process, one per class)**

- Family: for each class, a Poisson process with a piecewise-constant rate, separately for Premium and for Standard calls. The rate is constant within each half-hour period and may differ between periods. For each class and simulated period, the rate is multiplied by a random factor `G` with mean 1, drawn once per simulated period and class: `G` is gamma with shape `k_{c,p}` and scale 1/`k_{c,p}`. If `k_{c,p}` is infinite, `G` = 1 (plain Poisson). So the number of calls of a class in a period is negative-binomial (overdispersed) when `k_{c,p}` is finite. The two classes are independent of each other and of service times.
- Rate: one constant rate per class and per half-hour period. Parameters: `lambda_{c,p}` for class `c` (`P` or `S`) and period `p` (0 to 15), in calls per minute; and the shape `k_{c,p}` for each class and period.
- Fit: `lambda_{c,p}` = (number of calls of class `c` in period `p` over all days in `history.jsonl`, balked calls included) ÷ (number of distinct days in `history.jsonl` × 30 minutes). For `k_{c,p}`: let `m` be the mean, and `v` the sample variance (divisor n − 1), over the distinct days of the number of calls of class `c` in period `p` in each day (balked calls included). If `v` > `m`, `k_{c,p}` = `m`² ÷ (`v` − `m`); otherwise `k_{c,p}` is infinite.
- Simulation: when `fixed['arrivals']` is `None`, draw the arrival process of each class in the window from the window start `t_start` with exponential inter-arrival times, drawn with `rng`. The rate for class `c` is `lambda_{c,p}` × `G`, where `p` is the period being simulated and `G` is drawn once for that class and period (see Family; `G` = 1 if `k_{c,p}` is infinite). The rate does not change within the period, so no other rate applies in the window. Merge the two classes in time order and number the new callers `next_id + 1`, `next_id + 2`, … in order of time.

**2. Service requirements (lognormal, one distribution for all)**

- Family: lognormal, one distribution for all callers of both classes, served by any agent.
- Parameters: `mu` and `sigma`, the mean and the standard deviation (divisor n) of the natural logarithm of the service requirements.
- Fit: from all service requirements recorded in `history.jsonl` (the `service` field of each `starts` entry, over all callers and all agents). Every call that starts service has a recorded requirement, including calls still in service at the end of the last day.
- Simulation: when a caller starts service and no given value is supplied, draw its service requirement from this lognormal with `rng`.

**3. Remaining service of a caller already in service at `t_start`**

- Used only when the server's `total` is `None` in the given state.
- With elapsed service `e` (the given `elapsed`) and `F` the fitted lognormal distribution function, draw `u` uniform on (0, 1) with `rng` and set the total requirement to `T = F⁻¹(F(e) + u·(1 − F(e)))`, so that `T > e` (this is a draw from the lognormal conditioned on exceeding `e`). The remaining service is `T − e`. If `e` is 0, this is an ordinary lognormal draw.
- If `total` is given in the state, use it: the remaining service is `total − elapsed`.

**4. Patience of a Standard caller (used by rule 2 of *Dispatch*)**

- Family: uniform on the interval [`a`, `b`] minutes. Each Standard caller has its own patience `T`, the same family for all Standard callers. The bounds `a` and `b` are fitted (see *Fit*) and stored in `sim/params.json`.
- Fit: from `history.jsonl`, with the waiting callers at each instant reconstructed from the `arrivals` and `starts` entries (times absolute: the time of a row plus 30 times its `period`; a caller is waiting at an instant if it arrived at or before it and has not started service before it; starts at the same instant are taken in the order of the `starts` list).
  - `a` = the smallest `w` among the starts of Standard callers at an instant when at least one Premium caller is waiting, where `w` is the start time minus the caller's arrival time; rounded down to 0.1 minute.
  - `b` = the largest `w` among the starts of Premium callers at an instant when at least one Standard caller is waiting, where `w` is the start time minus the arrival time of the longest-waiting Standard caller; rounded up to 0.1 minute.
- Simulation: when a Standard caller joins the queue (arrival, and no given state), draw `u` uniform on (0, 1) with `rng` and set `T` = `a` + `u` × (`b` − `a`). `T` belongs to that caller and is used only in rule 2 of *Dispatch*.
- A Standard caller already waiting in the given state at `t_start`, whose wait at `t_start` is `w₀` (the state's `t_start` minus `arr`): if `w₀` ≥ `b`, set `T` = `w₀`, so that it is taken by rule 2 at `t_start` if it is `S*`; otherwise draw `T` uniform on [max(`w₀`, `a`), `b`] with `rng`. This is the patience conditioned on not having been reached before `t_start`, and on being at least `a`.

### Changes from the previous version

- Arrivals (input model 1): was: Poisson with the rate `lambda_{c,p}` only. Now: the rate is multiplied by a random factor `G` per class and simulated period, gamma with mean 1 and shape `k_{c,p}` fitted from the variance of the daily counts of that class and period (`k_{c,p}` = `m`² ÷ (`v` − `m`) when `v` > `m`, infinite otherwise, which gives plain Poisson). `lambda_{c,p}` fit unchanged.

## Data (days 1–15)

- `data/history.jsonl`: one line per 30-minute period (16 periods per day; every day starts empty). Fields:
  - `day`, `period` (0–15)
  - `state`: the system state at the start of the period, in the format of the interface below (with `today`)
  - `arrivals`: the callers that arrived in the period (those who balked too), each `{"t": time, "id": id, "cls": ...}` (`cls`: `P` (Premium) or `S` (Standard)), times in minutes from the period start
  - `service`: `{"1": [...], "2": [...], "3": [...]}`, the service requirements (minutes) of the callers each server started in the period, in the order that server started them
  - `starts`: every start of service in the period, in order: `{"t", "server", "id", "wait", "cls", "service"}` (`wait`: time since the caller joined that queue; `service`: its service requirement)
  - `y1`, `y2`, `y3`, `y4`: the recorded outputs (defined below)
- `data/events.csv`: the event log, with columns `day, period, time, event, id, server`. Events are `arrive`, `start`, `depart` and `balk` (an arriving caller who leaves at once, without joining the queue; it has no `arrive` row); `server` is 1, 2 or 3 for `start` and `depart`. Callers are numbered 1, 2, 3, … within each day in order of arrival. Servers: the three agents (servers 1, 2 and 3).

## Outputs per period

- `y1`: mean wait (minutes, from the call to the start of service) of the **Premium** callers who **start** service in the period (also those who start at once, with wait 0), or NaN if none start
- `y2`: the same, for the **Standard** callers
- `y3`: of the **Premium** callers who call in the period, the share who **balked**, or NaN if none call
- `y4`: the same, for the **Standard** callers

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
  - the queues (`queue`: the callers waiting for an agent): each waiting caller is `{'id': id, 'arr': a, 'q': q, 'cls': ...}`, with `arr` its arrival time and `q` the time it joined this queue; times are in minutes relative to the **period start**, so they are ≤ `t_start`. The order of the list carries no rule
  - `s1`, `s2`, `s3`: `None` if the server is free, otherwise the caller it is serving, with the same fields plus `'elapsed'` (the service already received by `t_start`) and `'total'` (the full service requirement). `total` may be `None`; then draw the remaining service time given the elapsed time. If it is given, use it. A caller whose `total − elapsed` is 0 ends at `t_start`
  - `today`: everything recorded since the start of the day up to `t_start`: `clock` = `{day, period, minutes}` with the minutes since the day began; `arrivals` = `[time, id, cls]`; `starts` = `[time, server, id, wait]`; `completions` = `[time, server, id, service time]`; `abandonments` = `[time, id, cls]` (the callers who balked); `servers` = for each server `{busy, last_completion}`. Lists are oldest first, all empty at the start of a day; times are in minutes from the period start, negative if before it. It is given, you do not return it: if a rule depends on what happened earlier in the day, work it out from `today` and track what happens after `t_start` in your own variables. Do not change it
- `period`: period of the day, 0–15
- `fixed`: `{'arrivals': list or None, 'service': dict or None}`
  - `arrivals` given: the arrivals of the **whole** period, each `{'t': time, 'id': id, 'cls': ...}`, times in minutes from the period start. Use exactly these (times, ids and cls) instead of simulating arrivals; arrivals before `t_start` are already in `state` and must be skipped
  - `service` given: `{"1": [...], "2": [...], "3": [...]}`, for each server the service requirements, in order, of the callers that server **starts** at or after `t_start`; if a server's list runs out, draw further ones
  - `None`: simulate that input from your fitted model. New arrivals are numbered `next_id + 1`, `next_id + 2`, … in order of time
- `rng`: a `numpy.random.Generator`. Use it for **all** randomness
- `t_start`, `t_stop`: process every event at a time `t` with `t_start ≤ t < t_stop`. Events exactly at `t_start` are processed, and the rules are applied to the given state at `t_start` itself (a free server that may start a caller at `t_start` does so); events at `t_stop` or later are not. Compare times with a tolerance of 1e-6 minutes. The defaults simulate the whole period
- `y1` to `y4` are computed over `[t_start, t_stop)` (`y4` over the window's length)
- `record=True`: also return
  - `'events'`: a list of every event processed, in processing order, each a tuple `(time, event, id, server)` with `event` one of `'arrive'`, `'start'`, `'depart'`, `'balk'` (an arriving caller who leaves at once, instead of `'arrive'`), and `server` 1, 2 or 3 for `'start'` and `'depart'` and `None` for `'arrive'` and `'balk'`. Times are relative to the period start. A caller leaves when the call ends; an arriving caller may balk (leave at once, without joining the queue).
  - `'state'`: the state at `t_stop` (after every event before `t_stop`), in the same format as the input `state` but without `'today'`: `next_id`, the queues, and the servers with `elapsed` measured up to `t_stop` and `total` filled in
  - `'inputs'`: `{'arrivals': [...], 'service': {"1": [...], "2": [...], "3": [...]}}`: the arrivals processed in the window, in the format of `fixed['arrivals']`, and for each server the service requirements of the callers it started in the window, in order (given or drawn)

The simulator must not read files at call time beyond what it loads once at import (for example `sim/params.json`). It must not read `data/` at call time.

## How you will work

You work in rounds. When you have a version ready, end your message with a line `READY FOR REVIEW` and a short summary of what you built or changed.

After each `READY FOR REVIEW`, your simulator is tested. **The results go to the collector, not to you.** The collector decides whether the System description needs to change. When it has changed, you will be asked to build again; read this file from disk and update your model to match the new description.
