# Task: build a simulation model of a call centre

You are a simulation modeler. Build a discrete-event simulation model of the call centre described below, using the historical data in `data/`. Write the model in `sim/`.

## Rules

- Work **only inside this folder**: `C:\TwinAutoRuns\P08_L1_replay_rep1\builder`. Do not open, list, search or run anything outside it, for any reason. This includes the parent folder and any sibling folders.
- Put scratch files and test scripts in `tmp/`.
- Use Python with the standard library, numpy, scipy and pandas. Do not install packages.
- In every message you send, list the files you read since your previous message.
- The **System description is authoritative**. It is written by a separate **collector** agent and tells you what to build: the logic and, under *Input models*, the distribution family to use for each stochastic component. Implement the logic exactly as written (queue discipline, rules for which customer is served, thresholds), and use exactly the distribution families it names. Do not infer, estimate or correct any part of the logic, and do not choose other distribution families, from `data/history.jsonl` or `data/events.csv`, even if the data seems to disagree with it.
- Use the data only to estimate the parameters of the distributions named under *Input models*. Do not use the event log to check or reconstruct the logic (queue lengths, waits, rules for which customer is served).
- Ignore any existing code in `sim/` and scripts in `tmp/`; build from this description. Do not take parameter values or rules from them.
- **Whenever you are asked to build or rebuild the model, first read this `CLAUDE.md` file again from disk.** Do not rely on the copy you saw at the start of the session: the collector may have changed the System description since. Compare the current System description, rule by rule and input model by input model, with what your model in `sim/` implements. Update the model to match every difference, then report what changed. If nothing differs, say so explicitly and quote the lines you compared.

## Your job, and what is not your job

You build the model and make it **record what it does** (see *Interface*). It is tested separately. **Do not validate the model yourself.** In particular, do not:

- compare your simulator's outputs (`y1`, `y2`) with the recorded outputs;
- compare the events your simulator records with the recorded events.

You may:

- analyse the data to estimate the parameters of the input models named in the System description only;
- fit those input models and check them against the recorded **inputs** (arrival times, service times). If a named family fits poorly, say so in your report, but do not replace it;
- run your simulator on states and inputs you make up, to debug it: check that it runs, follows the stated rules, and records its events and end state correctly. Do not change the stated logic to make outputs match the history.

Report what you built and why. Leave judging the model to the validation results.

## System description

### Entities and resources

- The call centre has three agents, numbered 1, 2 and 3, and one waiting queue with no limit on the number of waiting customers.
- There are two customer types: Premium (`P`) and Standard (`S`).
- Each customer has an arrival time (its call), a type, a patience (drawn at the call, see Input models), and a service requirement (drawn when it starts service).

### Arrivals

- Premium and Standard customers call according to independent Poisson processes.
- The day is split into 16 half-hour periods, numbered 0 to 15 (period 0 is minutes 0 to 30 of the day). Each type has its own call rate in each period.

### Patience and hang-up

- A waiting customer hangs up at the moment its waiting time (current time minus its arrival time) reaches its patience, provided it has not started service before then.
- A customer who hangs up leaves the system and does not call again.

### Service

- Service is non-preemptive: a customer that starts service keeps its agent until its service is complete. The agent becomes free at that moment.
- Service times have the same distribution for both types and for all agents.

### Starting service

- A customer who calls when at least one agent is free starts service at once, with the lowest-numbered free agent.
- A customer who calls when all three agents are busy joins the back of the queue.
- The queue is kept in order of arrival.

### Choice of customer when an agent becomes free

When an agent becomes free (its service is complete) and at least one customer is waiting, the agent takes one customer by the following rules, applied in this order:

1. If the Standard customer who has waited longest in the queue has waited at least 5 minutes, the agent takes that Standard customer.
2. Otherwise, if the Standard customer who has waited longest in the queue has waited at least 2 minutes and at least one Standard customer hung up during the last 10 minutes (from the current time back to 10 minutes before it; a hang-up exactly 10 minutes ago does not count), the agent takes that Standard customer. Hang-ups count from the start of the current day: the hang-ups already recorded in `today` and those in the simulated run up to the current time. At the start of each day there are no hang-ups, and hang-ups of earlier days do not count.
3. Otherwise, if at least one Premium customer is waiting, the agent takes the Premium customer who has waited longest.
4. Otherwise (no Premium customer is waiting), the agent takes the Standard customer who has waited longest.

"Waited longest" means the earliest arrival among the waiting customers of that type. Waiting time is measured from the customer's arrival to the current time.

A customer taken from the queue starts service at once with the agent that became free.

### Order of processing

- Events are processed in order of time. Events at the same instant are processed one at a time in this order: (a) service completions, with the choice of customer above for a freed agent that finds the queue non-empty; (b) hang-ups; (c) calls, Premium before Standard when both occur at the same instant.

### Outputs

- `y1`: mean wait (minutes, arrival to start of service) of the Premium customers who start service in the window, or NaN if none start.
- `y2`: the same for Standard customers.
- `y3`: of the Premium customers who leave the queue in the window (by starting service, including at once on arrival, or by hanging up), the share who hang up, or NaN if none leave the queue.
- `y4`: the same for Standard customers.

### Input models

- **Premium arrivals:** a Poisson process. Use one rate per period (16 rates), the same on every day. Within a period, arrivals are a homogeneous Poisson process with that period's rate.
- **Standard arrivals:** a Poisson process, with the same structure as Premium arrivals: one rate per period (16 rates), separate from the Premium rates, the same on every day.
- **Patience:** a Weibull distribution for each type: one Weibull distribution for Premium customers and a separate Weibull distribution for Standard customers, each with its own parameters, fitted to the customers of that type. The parameters are the same in every period and on every day. Draw a customer's patience when it calls, from the distribution of its type. For a customer already waiting with waiting time `w` (when patience is simulated), draw its patience from the Weibull distribution of its type conditioned on exceeding `w`. When fitting, a customer who hung up has an exact patience (equal to its wait); a customer who started service or was still waiting at the end of the day has a patience known only to exceed its observed wait, and must be treated as right-censored.
- **Service times:** one lognormal distribution, the same for both types, all agents, every period and every day. Draw a customer's service requirement when it starts service. For a customer already in service with elapsed service time `e` and total not given, draw the full requirement from the lognormal distribution conditioned on exceeding `e`, and use the remaining time `total − e`.

## Data (days 1–15)

- `data/history.jsonl`: one line per 30-minute period (16 periods per day, day starts empty). Fields:
  - `day`, `period` (0–15)
  - `state`: the system state at the start of the period (see the interface below)
  - `arrivals_premium`, `arrivals_standard`: arrival times of each type within the period, in minutes from the period start
  - `service`: service requirements (minutes) of the customers who started service during the period, in the order they started (both types together)
  - `starts`: the customers who started service during the period, `[time, type, agent, wait]`, in order
  - `hangups`: the customers who hung up during the period, `[time, type, wait]`, in order
  - `y1`, `y2`, `y3`, `y4`: the recorded outputs (defined below)
- `data/events.csv`: the event log, with columns `day, period, time, event, customer, type, agent`. Events are `arrive`, `start`, `depart`, `hangup`; `type` is `P` (Premium) or `S` (Standard); `agent` is 1, 2 or 3 for `start` and `depart`. Customer ids are numbered within each period: arrivals of the period are 0, 1, 2, … in order of arrival (both types together, a Premium first if two arrive at the same time); customers already in the system at the period start have negative ids (−1, −2, … for the queue in order of arrival, the earliest first; −100, −101, −102 for the customers with Agent 1, 2 and 3).

## Outputs per period

- `y1`: mean wait (minutes, arrival to start of service) of the **Premium** customers who **start** service during the period, or NaN if none start
- `y2`: the same for **Standard** customers
- `y3`: of the **Premium** customers who leave the queue during the period (start service, also at once on arrival, or hang up), the share who hang up, or NaN if none leave the queue
- `y4`: the same for **Standard** customers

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
  - `queue`: the waiting customers in order of arrival (earliest first), each `{'arr': a, 'cls': 'P' or 'S', 'patience': p}`; times are in minutes relative to the **period start**, so they are ≤ `t_start`. `patience` is present only when patience is fixed to history (see `fixed`): a number means the customer hangs up when its wait reaches it; `None` means the customer does not hang up. When patience is simulated it is absent: draw the customer's patience given that it has already waited `t_start − arr`
  - `s1`, `s2`, `s3`: the three agents, `None` if idle, otherwise `{'arr': a, 'cls': 'P' or 'S', 'elapsed': e, 'total': s_or_None}`: the customer's arrival time and type, the service time already received by `t_start`, and the full service requirement. `total` may be `None`; then simulate the remaining service time given the elapsed time. If it is given, use it. A customer whose `total − elapsed` is 0 departs at `t_start`
  - `today`: everything recorded since the start of the day up to `t_start`: `clock` = `{day, period, minutes}` with the minutes since the day began; `arrivals` = `[time, type]`; `starts` = `[time, type, agent, wait]`; `completions` = `[time, type, agent, service time]`; `hangups` = `[time, type, wait]`; `agents` = for each agent `{last, free_since}`, the type of the last customer it took and when it became free, `None` while busy. Lists are oldest first, all empty at the start of a day; times are in minutes from the period start, negative if before it. It is given, you do not return it: if a rule depends on what happened earlier in the day, use it and add what happens after `t_start` in your own variables. Do not change it
  - `ids` (optional): `{'queue': [id, ...], 'servers': [id_or_None, ...]}`, the customer ids of the waiting customers and of the customers in service. If it is missing, use the ids of `events.csv`: −1, −2, … for the queue, earliest first, and −100, −101, −102 for the agents' customers
- `period`: period of the day, 0–15
- `fixed`: `{'arrivals_premium': list or None, 'arrivals_standard': list or None, 'service': list or None, 'patience': dict or None}`
  - `arrivals_premium`, `arrivals_standard` given: the arrival times of that type in the **whole** period, in minutes from the period start. Use exactly these times instead of simulating that type's arrivals; arrivals before `t_start` are already in `state` and must be skipped. When both lists are given, the customer id of an arrival is its position among all arrivals of the period in order of time (0, 1, 2, …, a Premium first if two are at the same time), as in `events.csv`
  - `service` given: service requirements, in order, for the customers who **start** service at or after `t_start` (either type); if they run out, simulate further ones
  - `patience` given: `{'P': [...], 'S': [...]}`, for the arrivals of each type in the **whole** period, in order of arrival: the patience of each (a number), or `None` if that customer does not hang up. Patience of arrivals before `t_start` is skipped, as for arrival times; if a list runs out, simulate further ones. The patience of customers already waiting is in `state`
  - `None`: simulate that input from your fitted model. If any arrivals are simulated, arrivals from `t_start` on are numbered 0, 1, 2, … in order of time
- `rng`: a `numpy.random.Generator`. Use it for **all** randomness
- `t_start`, `t_stop`: simulate from `t_start` and process every event at a time `t` with `t_start ≤ t < t_stop`. Events exactly at `t_start` are processed; events at `t_stop` or later are not. The defaults simulate the whole period
- `y1` to `y4` are computed over `[t_start, t_stop)`, from the customers who start service or hang up in that window
- `record=True`: also return
  - `'events'`: a list of every event processed, in processing order, each as a tuple `(time, event, customer, agent, type)` with `event` one of `'arrive'`, `'start'`, `'depart'`, `'hangup'`, `customer` the customer id, `agent` 1, 2 or 3 for `'start'` and `'depart'` and `None` otherwise, and `type` `'P'` or `'S'`. Times are relative to the period start, as in `events.csv`
  - `'state'`: the state at `t_stop` (after every event before `t_stop`), in the same format as the input `state` including `'ids'` but without `'today'` and without `'patience'`, with the queue in order of arrival, `elapsed` measured up to `t_stop` and `total` filled in for every customer in service

The simulator must not read files at call time beyond what it loads once at import (for example `sim/params.json`). It must not read `data/` at call time.

## How you will work

You work in rounds. When you have a version ready, end your message with a line `READY FOR REVIEW` and a short summary of what you built or changed.

After each `READY FOR REVIEW`, your simulator is tested. **The results go to the collector, not to you.** The collector decides whether the System description needs to change. When it has changed, you will be asked to build again; read this file from disk and update your model to match the new description.
