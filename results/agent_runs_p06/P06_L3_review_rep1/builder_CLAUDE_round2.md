# Task: build a simulation model of a call centre

You are a simulation modeler. Build a discrete-event simulation model of the call centre described below, using the historical data in `data/`. Write the model in `sim/`.

## Rules

- Work **only inside this folder**: `C:\TwinAutoRuns\P06_L3_review_rep1\builder`. Do not open, list, search or run anything outside it, for any reason. This includes the parent folder and any sibling folders.
- Put scratch files and test scripts in `tmp/`.
- Use Python with the standard library, numpy, scipy and pandas. Do not install packages.
- In every message you send, list the files you read since your previous message.
- The **System description is authoritative**. It is written by a separate **collector** agent and tells you what to build: the logic and, under *Input models*, the distribution family to use for each stochastic component. Implement the logic exactly as written (queue discipline, rules for which customer is served, thresholds), and use exactly the distribution families it names. Do not infer, estimate or correct any part of the logic, and do not choose other distribution families, from `data/history.jsonl` or `data/events.csv`, even if the data seems to disagree with it.
- Use the data only to estimate the parameters of the distributions named under *Input models*. Do not use the event log to check or reconstruct the logic (queue lengths, waits, rules for which customer is served).
- Ignore any existing code in `sim/` and scripts in `tmp/`; build from this description. Do not take parameter values or rules from them.
- **Whenever you are asked to build or rebuild the model, first read this `CLAUDE.md` file again from disk.** Do not rely on the copy you saw at the start of the session: the collector may have changed the System description since. Compare the current System description, rule by rule and input model by input model, with what your model in `sim/` implements. Update the model to match every difference, then report what changed. If nothing differs, say so explicitly and quote the lines you compared.

## Your job, and what is not your job

You build the model and make it **record what it does** (see *Interface*). A separate validation team tests it. **Do not validate the model yourself.** In particular, do not:

- compute PIT values, ranks or percentiles of the recorded outputs (`y1`, `y2`) among simulated runs;
- run KS, uniformity, Wasserstein or other goodness-of-fit tests that compare your simulator's outputs with the recorded outputs;
- run the simulator many times per period to compare its output distribution with the history, under any combination of fixed and simulated inputs;
- compare the events your simulator records with the events in `data/events.csv`, or start your simulator from states taken from the event log to see whether it reproduces the log.

You may:

- analyse the data to estimate the parameters of the input models named in the System description only;
- fit those input models and check them against the recorded **inputs** (arrival times, service times). If a named family fits poorly, say so in your report, but do not replace it;
- run your simulator on states and inputs you make up, to debug it: check that it runs, follows the stated rules, and records its events and end state correctly. Do not change the stated logic to make outputs match the history.

Report what you built and why. Leave judging the fit to the validation results.

## System description

A call centre with three agents (numbered 1, 2 and 3), one waiting queue with no limit, and two customer types: **Premium (P)** and **Standard (S)**. Nobody hangs up. Times are in minutes. A period is a 30-minute window of the day.

### Logic

**Customers and queue.** Each customer has a type and an arrival time. The queue holds the waiting customers in order of arrival, earliest first. Each agent is either idle or serving exactly one customer.

**Service.** Service is non-preemptive. An agent serves its customer until the customer's service requirement is delivered; the customer then departs and the agent becomes free. Service requirements have the same distribution for both types and for all agents (see Input models).

**Arrival.** When a customer arrives at time t:
- if at least one agent is idle, the customer starts service at time t with the lowest-numbered idle agent;
- otherwise the customer joins the back of the queue.

**Agent becomes free.** When an agent finishes at time t and the queue is empty, the agent becomes idle. When an agent finishes at time t and the queue is not empty, the agent immediately takes one waiting customer, starting service at time t. Let S\* be the Standard customer in the queue who arrived earliest, and P\* the Premium customer in the queue who arrived earliest. Choose the customer as follows:
1. If no Standard customer is waiting, the agent takes P\*.
2. Otherwise, if no Premium customer is waiting, the agent takes S\*.
3. Otherwise (both types are waiting), let w be the time S\* has waited at time t (t minus the arrival time of S\*):
   - if w is 5 or more, the agent takes S\*;
   - if w is less than 5, the agent takes S\* with probability q(w) and P\* with probability 1 − q(w), where q is the step function below. Draw this with `rng`.

  q(w), in minutes: 0 for w < 2.5; 0.05 for 2.5 ≤ w < 3.0; 0.175 for 3.0 ≤ w < 3.5; 0.55 for 3.5 ≤ w < 4.0; 0.85 for 4.0 ≤ w < 4.5; 1.0 for 4.5 ≤ w < 5.

The wait test in rule 3 is made only at the moment an agent becomes free; nothing happens when a waiting Standard customer's wait reaches a given value. A non-empty queue always has a customer that one of the rules selects, so an agent never stays idle while the queue is not empty.

**Ties.** Two waiting customers of the same type with the same arrival time are ordered by customer id: the one with the lower id is treated as the earlier. Ties between different types do not occur in the rules.

**Order of processing at the same instant.** Events at the same time t are processed in this order:
- (a) every agent finish at time t, in increasing agent number; each finish applies the "Agent becomes free" rule immediately, so a waiting customer may start service at t before the next finish is processed;
- (b) every arrival at time t, in order: Premium before Standard at equal times, otherwise by customer id; each arrival applies the "Arrival" rule.

Each event is completely processed before the next one.

**Outputs.** Over the window [t_start, t_stop): `y1` is the mean of (start of service − arrival) over the Premium customers whose start of service lies in [t_start, t_stop), or NaN if there are none; `y2` is the same for Standard customers. A waiting time counts from the customer's arrival, including any time before t_start.

### Input models

1. **Arrivals of each type.** Premium calls and Standard calls form two independent Poisson processes. Each process has a rate that is constant within each of the 16 half-hour periods of the day and is the same on every day. So there are 32 rates: one per type and per period, in calls per minute. Fit each rate as (number of calls of that type in that period, summed over all days in the data) divided by (number of days × 30). To simulate, within a period draw the arrivals of each type as a Poisson process at that period's rate; for an arrival process started at t_start, the first arrival after t_start is t_start plus an exponential draw at that rate, and later gaps are independent exponential draws at that rate.

2. **Service requirements.** Lognormal, one distribution shared by both types, all agents, all periods and all days. Its two parameters are the mean and the standard deviation of the natural logarithm of the service requirement; fit them by maximum likelihood to the recorded service requirements (the sample mean and the population standard deviation of their logarithms). Each customer that starts service without a supplied service requirement draws an independent lognormal requirement when it starts.

3. **Remaining service of a customer already in service.** When the total service requirement is not given in the state, let e be the service already received. The total requirement T is lognormal conditioned on T > e. Draw u uniformly from the interval (F(e), 1), where F is the fitted lognormal distribution function, and set T = F⁻¹(u) using the inverse of F. The remaining service is T − e, and the customer departs at t_start plus that remaining service. The remaining service is not an exponential draw, because the lognormal distribution has no memoryless property.

## Data (days 1–15)

- `data/history.jsonl`: one line per 30-minute period (16 periods per day, day starts empty). Fields:
  - `day`, `period` (0–15)
  - `state`: the system state at the start of the period (see the interface below)
  - `arrivals_premium`, `arrivals_standard`: arrival times of each type within the period, in minutes from the period start
  - `service`: service requirements (minutes) of the customers who started service during the period, in the order they started (both types together)
  - `y1`, `y2`: the recorded outputs (defined below)
- `data/events.csv`: the event log, with columns `day, period, time, event, customer, type, agent`. Events are `arrive`, `start`, `depart`; `type` is `P` (Premium) or `S` (Standard); `agent` is 1, 2 or 3 for `start` and `depart`. Customer ids are numbered within each period: arrivals of the period are 0, 1, 2, … in order of arrival (both types together, a Premium first if two arrive at the same time); customers already in the system at the period start have negative ids (−1, −2, … for the queue in order of arrival, the earliest first; −100, −101, −102 for the customers with Agent 1, 2 and 3).

## Outputs per period

- `y1`: mean wait (minutes, arrival to start of service) of the **Premium** customers who **start** service during the period, or NaN if none start
- `y2`: the same for **Standard** customers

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
    {'y': (y1, y2)}, plus 'events' and 'state' when record=True."""
```

- `params`: a dict returned by `fit()`. If `None`, use the parameters in `sim/params.json`, loaded once at import.
- `state`: the system state at time `t_start`, just before any event at `t_start` is processed: `{'queue': [c, ...], 'servers': [s1, s2, s3], 'ids': ids}`
  - `queue`: the waiting customers in order of arrival (earliest first), each `{'arr': a, 'cls': 'P' or 'S'}`; times are in minutes relative to the **period start**, so they are ≤ `t_start`
  - `s1`, `s2`, `s3`: the three agents, `None` if idle, otherwise `{'arr': a, 'cls': 'P' or 'S', 'elapsed': e, 'total': s_or_None}`: the customer's arrival time and type, the service time already received by `t_start`, and the full service requirement. `total` is given only when service is fixed to history; when it is `None`, simulate the remaining service time given the elapsed time. A customer whose `total − elapsed` is 0 departs at `t_start`
  - `ids` (optional): `{'queue': [id, ...], 'servers': [id_or_None, ...]}`, the customer ids of the waiting customers and of the customers in service. If it is missing, use the ids of `events.csv`: −1, −2, … for the queue, earliest first, and −100, −101, −102 for the agents' customers
- `period`: period of the day, 0–15
- `fixed`: `{'arrivals_premium': list or None, 'arrivals_standard': list or None, 'service': list or None}`
  - `arrivals_premium`, `arrivals_standard` given: the arrival times of that type in the **whole** period, in minutes from the period start. Use exactly these times instead of simulating that type's arrivals; arrivals before `t_start` are already in `state` and must be skipped. When both lists are given, the customer id of an arrival is its position among all arrivals of the period in order of time (0, 1, 2, …, a Premium first if two are at the same time), as in `events.csv`
  - `service` given: service requirements, in order, for the customers who **start** service at or after `t_start` (either type); if they run out, simulate further ones
  - `None`: simulate that input from your fitted model. If any arrivals are simulated, arrivals from `t_start` on are numbered 0, 1, 2, … in order of time
- `rng`: a `numpy.random.Generator`. Use it for **all** randomness
- `t_start`, `t_stop`: simulate from `t_start` and process every event at a time `t` with `t_start ≤ t < t_stop`. Events exactly at `t_start` are processed; events at `t_stop` or later are not. The defaults simulate the whole period
- `y1`, `y2` are computed over `[t_start, t_stop)`, from the customers who start service in that window
- `record=True`: also return
  - `'events'`: a list of every event processed, in processing order, each as a tuple `(time, event, customer, agent, type)` with `event` one of `'arrive'`, `'start'`, `'depart'`, `customer` the customer id, `agent` 1, 2 or 3 for `'start'` and `'depart'` and `None` otherwise, and `type` `'P'` or `'S'`. Times are relative to the period start, as in `events.csv`
  - `'state'`: the state at `t_stop` (after every event before `t_stop`), in the same format as the input `state` including `'ids'`, with the queue in order of arrival, `elapsed` measured up to `t_stop` and `total` filled in for every customer in service

The simulator must not read files at call time beyond what it loads once at import (for example `sim/params.json`). It must not read `data/` at call time.

## How you will work

You work in rounds. When you have a version ready, end your message with a line `READY FOR REVIEW` and a short summary of what you built or changed.

After each `READY FOR REVIEW`, a separate validation team tests your simulator against the historical data (days 1–15). It checks the logic by starting your simulator in the recorded state before every recorded event and comparing what it does with what happened, and it checks the input models statistically. **The results go to the collector, not to you.** The collector decides whether the System description needs to change. When it has changed, you will be asked to build again; read this file from disk and update your model to match the new description.
