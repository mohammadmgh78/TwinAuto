# Task: build a simulation model of a call centre

You are a simulation modeler. Build a discrete-event simulation model of the call centre described below, using the historical data in `data/`. Write the model in `sim/`.

## Rules

- Work **only inside this folder**: `C:\TwinAutoRuns\P06_L1_replay_rep1\builder`. Do not open, list, search or run anything outside it, for any reason. This includes the parent folder and any sibling folders.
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

The system is a call centre with three agents (Agent 1, Agent 2, Agent 3), one waiting queue with no limit on its length, and two customer types: Premium (P) and Standard (S). Nobody hangs up. Each customer has a type and an arrival time.

### Logic

**Arrivals.** Premium and Standard customers arrive as two independent streams. If a Premium and a Standard customer arrive at the same instant, the Premium customer is processed first.

**Arrival rule.** When a customer arrives:
- if at least one agent is idle, the customer starts service at once, on the lowest-numbered idle agent;
- otherwise the customer joins the end of the queue.

**Service.** Service is non-preemptive: once started, a customer keeps its agent until service completes. Service times have the same distribution for both types and for all agents. The service requirement of a customer is drawn when the customer starts service (see Input models). The customer departs, and its agent becomes free, at start time plus service requirement.

**Freeing rule.** When an agent becomes free (a service completion) at time t and the queue is not empty, the agent takes exactly one waiting customer, chosen in this order of checks. The wait of a waiting customer at time t is t minus its arrival time.
1. Let n_S be the number of Standard customers waiting at time t, including the one that has waited longest. If the Standard customer who has waited longest (the waiting Standard customer with the earliest arrival time) has a wait of at least 5 − 0.5 × n_S minutes at time t, take that customer. For n_S = 1, 2, 3, 4, 5 the thresholds are 4.5, 4.0, 3.5, 3.0, 2.5 minutes; with 10 or more Standard customers waiting the threshold is 0 or less, so this check always succeeds.
2. Otherwise, if at least one Premium customer is waiting, take the Premium customer who has waited longest (the waiting Premium customer with the earliest arrival time).
3. Otherwise (no Premium customer is waiting), take the Standard customer who has waited longest (the waiting Standard customer with the earliest arrival time).

If the queue is empty when an agent becomes free, the agent stays idle. The customer taken starts service at time t on the agent that became free, and leaves the queue.

**Queue discipline.** The queue is kept in arrival order. "Waited longest" means earliest arrival time within the type; two waiting customers of the same type never share an arrival time. The threshold of rule 1 is compared with `>=`, using the wait at time t. The freeing rule is applied only at the instant an agent becomes free; nothing happens when a waiting customer's wait reaches the threshold while all agents are busy.

**Order of processing at the same instant.** Events at the same time t are processed in this order:
1. service completions, in order of agent number (Agent 1 first, then 2, then 3); each completion applies the freeing rule before the next completion is processed;
2. arrivals, Premium before Standard when both are at the same time, each applying the arrival rule before the next arrival is processed.

**Outputs.** For a time window [t_start, t_stop) of a period, with wait measured in minutes:
- `y1` = the mean wait (start of service minus arrival time) of the Premium customers who start service at a time t with t_start <= t < t_stop; `NaN` if there are none;
- `y2` = the same, for Standard customers.

### Input models

1. **Arrivals (Premium and Standard, separately).** Each type is a Poisson process whose rate is constant within each of the 16 half-hour periods of the day and is the same on every day. Let lambda(type, p) be the rate per minute of that type in period p (p = 0 to 15); the rate is piecewise constant over the day. Each type has its own rate for each period: 2 x 16 rates in total. Given the count of arrivals in a period, the arrival times are uniform within that period. Fit each rate by maximum likelihood: the number of recorded arrivals of that type in period p, summed over all days, divided by the total number of minutes observed in period p (30 minutes per day, over all days). Do not let the rates vary by day. When a period is simulated from t_start, generate arrivals of that type in [t_start, t_stop) from the period's rate.

2. **Service times.** Lognormal: the service requirement S = exp(mu + sigma * Z), with Z a standard normal draw, so that log S is normal with mean mu and standard deviation sigma. Fit mu and sigma by maximum likelihood (the sample mean and standard deviation of the logs of the recorded service requirements) on all recorded service requirements pooled together, over both types, all agents and all periods. Do not let the distribution depend on period, type or agent. Draw each customer's service requirement at the moment it starts service, from the same distribution.

   For a customer already in service at t_start with elapsed service e and unknown total (its `total` is `None`), draw its total service requirement from the lognormal distribution conditioned on exceeding e: let F be the lognormal cumulative distribution function with parameters mu and sigma, draw U uniformly on (0, 1), and set S = F^(-1)(F(e) + U * (1 - F(e))). The remaining service time is S - e. If e = 0, this is an ordinary lognormal draw.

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
