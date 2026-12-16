# Task: build a simulation model of a call centre

You are a simulation modeler. Build a discrete-event simulation model of the call centre described below, using the historical data in `data/`. Write the model in `sim/`.

## Rules

- Work **only inside this folder**: `C:\TwinAutoRuns\P06_L3_review_rep3\builder`. Do not open, list, search or run anything outside it, for any reason. This includes the parent folder and any sibling folders.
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

**Entities.** Customers of two types: Premium (P) and Standard (S). Three agents, numbered 1, 2 and 3; each agent is either idle or serving exactly one customer. One waiting queue, with no limit. Nobody leaves the queue without service. Each customer has an arrival time, a type and a service requirement. Service is non-preemptive: once started, a service runs to completion on the same agent.

**Events.** Arrivals (of either type) and departures (service completions).

**Arrival of a customer of type T at time t.**
- If at least one agent is idle, the customer starts service at time t with the lowest-numbered idle agent (see *Starting service*).
- Otherwise the customer joins the end of the queue, recording arrival time t and type T.

**Departure from agent k at time t.** The customer on agent k finishes and leaves. If the queue is non-empty, agent k immediately takes one customer by the selection rule below and starts its service at time t. If the queue is empty, agent k becomes idle.

**Selection rule.** Applied when an agent becomes free at time t and the queue is non-empty. Define:
- W = the waiting Standard customer with the earliest arrival time (the longest-waiting Standard customer), if any Standard customer is waiting;
- w = t minus the arrival time of W;
- nS = the number of Standard customers waiting, including W.

Then:
1. If a Standard customer is waiting and w + 0.5 × nS ≥ 5, take W.
2. Otherwise, if at least one Premium customer is waiting, take the Premium customer with the earliest arrival time (the longest-waiting Premium customer).
3. Otherwise (no Premium customer waiting, so W exists), take W.

The taken customer is removed from the queue. All waits and counts are evaluated at time t.

**Starting service.** A customer starting service at time t has wait t minus its arrival time. Its service requirement comes from the service input (see *Input models*). It leaves the agent at time t plus its requirement; this is a departure event at that time.

**Order of processing.** Events are processed in time order. Events at the same time are processed in this order:
- (a) departures first, in agent order 1, 2, 3; a departure's selection rule is applied before any arrival at the same time is processed;
- (b) a departure scheduled at the current time (a requirement of 0) is processed next, before any arrival at that time;
- (c) arrivals at that time: Premium before Standard; among arrivals of the same type, in the order given in the input.

**Starting state.** Given state at t_start. Before any event at t_start is processed, while some agent is idle and the queue is non-empty, the lowest-numbered idle agent takes a customer by the selection rule at t_start. Customers in service at t_start whose remaining service is 0 depart at t_start, as in (a).

**Window.** Process every event at time t with t_start ≤ t < t_stop, in order. Events at t_stop or later are not processed. Customers who started service before t_start are not recorded in the outputs.

**Outputs.** Consider the customers who start service at a time t with t_start ≤ t < t_stop.
- `y1` = mean wait (start of service minus arrival time) of those Premium customers; NaN if there are none.
- `y2` = the same for Standard customers.
Customers who are waiting at t_start count with their original arrival times.

### Input models

1. **Arrivals.** Two independent arrival processes, one for Premium and one for Standard. Each is a Poisson process whose rate is constant within each half-hour period of the day (periods 0 to 15) and depends only on the type and the period, not on the day. Family: Poisson (exponential inter-arrival times), with 16 piecewise-constant rates per type. Fit: the rate of a type in a period is the total number of arrivals of that type in that period over all days in the data, divided by (number of days × 30 minutes). Simulation: where the arrivals of a type are not given in `fixed`, generate the arrival times of that type in [t_start, t_stop) by drawing exponential gaps with the rate of the period, starting from t_start, and keep those before t_stop. Arrivals before t_start are not generated. Where a list is given in `fixed`, use it and generate no arrivals of that type.

2. **Service times.** Lognormal, with one pair of parameters shared by both types, all three agents, all periods and all days. Family: lognormal, meaning a requirement X = exp(μ + σ·Z) with Z standard normal. Fit: maximum likelihood on all service requirements in the data, which gives μ = mean of ln(x) and σ = standard deviation of ln(x) (divisor = number of requirements). The fitted mean is about 3.0 minutes and the coefficient of variation about 0.5.
   - A customer starting service without a given requirement draws its requirement from this lognormal, unconditionally.
   - Where `fixed['service']` is given, its values are used in order for the customers who start service at or after t_start; when they run out, draw from the lognormal.
   - A customer already in service at t_start whose total is given: its remaining service is total minus elapsed.
   - A customer already in service at t_start whose total is None, with elapsed time e: draw its total from the lognormal conditioned on exceeding e. Let F be the lognormal cumulative distribution function. Draw U uniformly from the interval (F(e), 1), set total = F⁻¹(U), and set remaining = total minus e. (With e = 0 this is an unconditional draw.) It departs at t_start plus remaining.
   - In each case the customer departs at t_start plus the remaining service.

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
