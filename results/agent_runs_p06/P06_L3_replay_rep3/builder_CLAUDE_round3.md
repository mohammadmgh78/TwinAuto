# Task: build a simulation model of a call centre

You are a simulation modeler. Build a discrete-event simulation model of the call centre described below, using the historical data in `data/`. Write the model in `sim/`.

## Rules

- Work **only inside this folder**: `C:\TwinAutoRuns\P06_L3_replay_rep3\builder`. Do not open, list, search or run anything outside it, for any reason. This includes the parent folder and any sibling folders.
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

All times are in minutes, relative to the start of the period (`t` in the rules below). The system has three agents, numbered 1, 2 and 3, and one waiting queue with no limit on its length. Two types of customer arrive: Premium (`P`) and Standard (`S`). Nobody leaves the queue without being served.

### Logic

**Arrivals.** A customer arrives at its arrival time and has a type. The arrival times and types come either from the fixed arrival lists (if given) or from the arrival models below.

**Service requirement.** A customer's service requirement is set when its service starts. The k-th customer to start service in the call (counting from the start of the simulated window, in processing order) takes the k-th value of the fixed service list if that list is given and has not run out; otherwise its requirement is drawn from the service model below. Service is non-preemptive: once started, the customer keeps its agent until its service has lasted its full requirement. The departure time is the start time plus the requirement.

**Arrival rule.** When a customer arrives:
1. If at least one agent is idle, the customer starts service at once with the lowest-numbered idle agent.
2. Otherwise, the customer joins the end of the queue.

**Agent-free rule.** When an agent completes a service (a departure), the agent becomes idle. If the queue is empty, it stays idle. If the queue is not empty, the agent immediately takes one waiting customer, chosen at this instant by the rules below, and starts its service at this instant. Let `w` be the time now.
1. Let `S*` be the Standard customer in the queue who arrived earliest (the Standard customer who has waited longest), and let `n_S` be the number of Standard customers in the queue (including `S*`). If `S*` exists and `(w − arrival(S*)) + 0.5 × n_S ≥ 5`, the agent takes `S*`.
2. Otherwise, if at least one Premium customer is in the queue, the agent takes the Premium customer who arrived earliest (the Premium customer who has waited longest).
3. Otherwise (no Premium customer is waiting), the agent takes `S*`.

If two waiting customers of the same type have the same arrival time, the one that is earlier in the queue order is taken. The queue is kept in order of arrival; removing a customer does not change the order of the others.

**Order of processing at the same instant.** Process events in time order. Events at the same time are processed in this order:
1. Every departure at that instant, one at a time, in agent-number order (1, then 2, then 3). Each departure applies the agent-free rule at once. A customer started by this rule with a requirement of zero departs at the same instant and is handled in this same departure stage, in the same agent-number order.
2. Then every arrival at that instant, one at a time. Premium arrivals are processed before Standard arrivals when both types arrive at the same instant. Each arrival applies the arrival rule at once.

A customer that arrives at an instant is therefore not in the queue when the agents that become free at that instant choose their customers.

**Window.** Process every event with time `t` such that `t_start ≤ t < t_stop`. Events at `t_stop` or later are not processed. A customer whose departure is at `t_stop` is still in service at `t_stop`.

**Recording.** Record each processed event in processing order: an arrival as `arrive`; a departure as `depart` with the agent number; a service start as `start` with the agent number. When a departure leads to a start, record the `depart` first and then the `start`. When an arriving customer starts at once, record `arrive` and then `start`. Customers are identified by the ids described in the interface.

**Outputs.** For each type, the wait of a customer is its service start time minus its arrival time. `y1` is the mean wait of the Premium customers whose service start time `t` satisfies `t_start ≤ t < t_stop`, or NaN if there are none. `y2` is the same for Standard customers. Customers who started service before `t_start` are not counted.

**Record of end state.** At `t_stop`, the queue is listed in order of arrival. For each agent in service, `elapsed` is `t_stop` minus its service start time, and `total` is its service requirement (for a customer whose requirement was drawn from the model, `total` is its elapsed time at `t_stop` plus the remaining draw).

**Customers already in the system at `t_start`.** Waiting customers keep their arrival times. For a customer in service at `t_start`, its departure is at `t_start + (total − elapsed)` if `total` is given. If `total` is `None`, its remaining service time is drawn from the service model below, and its departure is at `t_start` plus that draw. A customer whose departure is at `t_start` departs at `t_start`, and is processed as a departure at `t_start` in the first events of the window.

**Arrival times with the fixed lists.** When a fixed arrival list is given, only the arrivals in `[t_start, t_stop)` are used; the arrivals before `t_start` are skipped.

### Input models

Every stochastic component is one of the following. No other part of the system is random.

**Premium arrivals:** a Poisson process with a piecewise-constant rate, separate from the Standard process. The rate is constant within each of the 16 half-hour periods of the day and may differ between periods. In a simulated window, arrivals are generated from the rate of the period being simulated, using exponential inter-arrival times, and only arrivals in `[t_start, t_stop)` are generated. Fit the rate of each period by maximum likelihood: the number of Premium arrivals recorded in that period over all days in the data folder, divided by (the number of days in the data folder times 30 minutes). A rate of zero is allowed.

**Standard arrivals:** the same as Premium arrivals, with a separate rate for each of the 16 periods, fitted in the same way from the Standard arrivals. The Premium and Standard processes are independent of each other.

**Service requirements:** a lognormal distribution, with parameters `μ` (mean of the logarithm) and `σ` (standard deviation of the logarithm), the same for all customers, of both types, for all three agents, and the same in every period of the day. A requirement `X` is `exp(μ + σ·Z)` with `Z` a standard normal draw from `rng`, and is drawn at the start of the service. Fit `μ` and `σ` by maximum likelihood: `μ` is the mean and `σ` the standard deviation (dividing by the number of values) of the natural logarithms of all service requirements in the data folder.

**Remaining service of a customer in service at `t_start`** without a given `total`: let `e` be its elapsed time and `F` the lognormal distribution function. Draw `U` uniformly between `F(e)` and 1 (from `rng`), let `X = F⁻¹(U)`, and take the remaining time to be `X − e`. The departure is at `t_start + (X − e)`, and the record of `total` is `X`. This is the distribution of the requirement given that it exceeds `e`.

The fitted parameters (the 16 Premium rates, the 16 Standard rates, and `μ` and `σ` of the service distribution) are the dict returned by `fit()`.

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
