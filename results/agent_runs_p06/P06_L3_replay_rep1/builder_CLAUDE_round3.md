# Task: build a simulation model of a call centre

You are a simulation modeler. Build a discrete-event simulation model of the call centre described below, using the historical data in `data/`. Write the model in `sim/`.

## Rules

- Work **only inside this folder**: `C:\TwinAutoRuns\P06_L3_replay_rep1\builder`. Do not open, list, search or run anything outside it, for any reason. This includes the parent folder and any sibling folders.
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

### Logic

**Time and entities.** Time is measured in minutes. A day has 16 periods of 30 minutes; period p covers the minutes [30p, 30p + 30) of the day. Within a simulated period, times are measured from the period start. Customers are of two types: Premium (P) and Standard (S). There are three agents, numbered 1, 2 and 3, and one waiting line (the queue), with no limit on its length. Customers never leave the queue before service starts (nobody hangs up).

**State.** The state consists of the queue (the waiting customers in order of arrival, each with its arrival time and type) and, for each agent, either "idle" or the customer it is serving (arrival time, type, service time received so far, and total service requirement). Service is non-preemptive: a customer is served to completion by the agent that started it.

**Arrivals.** Premium and Standard customers arrive as two independent streams (see *Input models*). When a customer arrives at time t:
- if at least one agent is idle, the customer starts service at time t with the lowest-numbered idle agent;
- otherwise the customer joins the end of the queue.

**Service.** A customer that starts service at time t with service requirement W holds its agent until t + W, when it departs and the agent becomes free.

**Taking a customer from the queue.** An agent takes a customer from the queue only at the instant it becomes free (a departure). If the queue is empty, the agent stays idle. If the queue is not empty, the agent takes exactly one customer, by the first of the following rules that applies (t is the instant the agent became free):
1. Let H be the Standard customer in the queue who arrived earliest, and let k be the number of Standard customers in the queue (including H). If k ≥ 1 and t − (arrival time of H) is at least 5 − 0.5 × k minutes, the agent takes H. (The threshold is 4.5 minutes when k = 1, 4.0 when k = 2, 3.5 when k = 3, 3.0 when k = 4, 2.5 when k = 5, and so on in steps of 0.5 minutes; when k = 10 or more it is zero or less, so H is always taken.)
2. Otherwise, if the queue contains at least one Premium customer, the agent takes the Premium customer who arrived earliest (first come, first served among Premium customers).
3. Otherwise (the queue contains no Premium customer), the agent takes H, the Standard customer who arrived earliest.

The customer taken starts service at time t with that agent, and its service requirement is drawn as described under *Input models*. The waiting time of a Standard customer is checked only at the instants when an agent becomes free; no other event triggers a check.

**Order of events.** Events are processed in order of time. Events at the same instant are processed in this order: first all departures (in order of agent number), each freeing its agent and applying the rules above; then all arrivals, in the order of their customer ids (a Premium arrival before a Standard arrival at the same instant). An arrival at the same instant as a departure therefore sees the agent that has just become free.

**Simulating a period.** A simulation of a period, or of the part of it from t_start to t_stop, starts from the given state at t_start and processes every event at a time t with t_start ≤ t < t_stop. At t_stop the state is kept as the start state of the next period. Each day starts with an empty queue and all three agents idle.

**Outputs.** For a window [t_start, t_stop), let a customer's wait be its start-of-service time minus its arrival time, counting every customer who starts service in the window (start time at or after t_start and before t_stop, whatever its arrival time).
- y1 = mean wait of the Premium customers who start service in the window.
- y2 = mean wait of the Standard customers who start service in the window.
- If no customer of that type starts service in the window, that output is NaN.

### Input models

1. **Premium arrivals.** A Poisson process with a piecewise-constant rate: one rate λP_p (customers per minute) for each period p = 0, …, 15, applying to the whole of period p on every day. Fit each λP_p by maximum likelihood: the number of Premium arrivals in period p over all days in the data, divided by (number of days × 30 minutes). Simulate arrivals in a window by drawing exponential interarrival times with rate λP_p, starting from the window's start within period p, and keeping the arrivals before the window's end. Use the rng for all draws.

2. **Standard arrivals.** As for Premium, with its own rates λS_p for p = 0, …, 15, fitted in the same way from the Standard arrivals. Standard arrivals are independent of Premium arrivals.

3. **Service times.** A lognormal distribution: a service requirement W satisfies log W ~ Normal(m, s²), with two parameters m (any real number) and s (positive). One pair (m, s) applies to all agents, both types and all periods; it does not vary over the day. Fit by maximum likelihood on all recorded service requirements of both types together: m is the mean of the natural logarithms of the service requirements, and s is the square root of the mean of the squared deviations of those logarithms from m (divisor n, not n − 1). Each customer that starts service without a fixed requirement draws W independently from this lognormal distribution at the start of its service.

4. **Remaining service of a customer already in service at t_start.** When the total service requirement is not fixed by the data, draw the total requirement W from the fitted lognormal distribution conditioned on W > elapsed, by inverse transform: let F be the lognormal cumulative distribution function with the fitted (m, s), let e be the elapsed service time, draw U uniformly from (0, 1) with rng, set u = F(e) + (1 − F(e)) × U, and set W = F⁻¹(u). The customer departs at t_start + (W − e). When the total service requirement is given, the customer departs at t_start + (total − elapsed).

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
