# Task: build a simulation model of a call centre

You are a simulation modeler. Build a discrete-event simulation model of the call centre described below, using the historical data in `data/`. Write the model in `sim/`.

## Rules

- Work **only inside this folder**: `C:\TwinAutoRuns\P06_L1_replay_rep2\builder`. Do not open, list, search or run anything outside it, for any reason. This includes the parent folder and any sibling folders.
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

A call centre with three agents (1, 2 and 3) and one waiting queue. Two types of customers call: Premium (P) and Standard (S). Customers are never lost and never leave; the queue has no limit.

### Logic

**Customers and queue.** Each call creates a customer with an arrival time and a type. Waiting customers form a single queue kept in order of arrival (earliest first). Each Premium or Standard customer's wait is measured from its arrival time to the start of its service.

**Service.** Service is non-preemptive. A customer's service requirement is drawn when its service starts (see Input models). It leaves the agent when the requirement has been received, and the agent becomes free at that instant. Service times do not depend on the customer's type or the agent.

**Arrival of a call.** When a customer arrives at time t:
- if at least one agent is free, the customer starts service at time t with the lowest-numbered free agent;
- otherwise the customer joins the end of the queue.

**Agent becomes free.** When an agent finishes service at time t and the queue is not empty, the agent takes one customer from the queue, by these rules in order:
1. Let n_S be the number of Standard customers in the queue at time t, counting all of them (including the one taken below). If the Standard customer who has waited longest (the one with the earliest arrival time) has waited at least 5 - n_S/2 minutes at time t (that is, t minus its arrival time is at least 5 - n_S/2), take that Standard customer. Otherwise rule 1 does not apply. Since the threshold 5 - n_S/2 is at most 5 minus half the number of waiting Standard customers, a queue with 10 or more Standard customers always satisfies rule 1 at once.
2. Otherwise, if at least one Premium customer is in the queue, take the Premium customer who has waited longest (the one with the earliest arrival time).
3. Otherwise, take the Standard customer who has waited longest (the one with the earliest arrival time).

The chosen customer starts service at time t with this agent. If the queue is empty, the agent becomes idle. An agent is never idle while the queue is not empty, because a call that arrives when an agent is free starts service at once and a freed agent takes from the queue at once. These rules are applied only when an agent becomes free; a customer leaving the queue never happens otherwise.

**Order of processing at the same instant.** Events are processed in time order. Events at the same instant are processed in this order:
1. all service completions at that instant, one agent at a time in increasing agent number; each applies the rules of "Agent becomes free" to the queue as it stands at that moment;
2. then the call arrivals at that instant, one at a time; if a Premium and a Standard call arrive at the same instant, the Premium call is processed first.

**Outputs for a period (or part of a period).** Let W be the window of time [t_start, t_stop). Every customer who starts service at a time in W has a wait (start time minus arrival time).
- y1 = the mean wait of the Premium customers who start service in W, or NaN if no Premium customer starts service in W.
- y2 = the same quantity for the Standard customers.

**Starting from a state.** The simulation starts from a given state at time t_start: the waiting customers (in order of arrival, with their arrival times and types) and, for each agent, either idle or serving a customer with its arrival time, type, the service time it has already received (elapsed), and its full requirement if known. A customer whose remaining service time (total minus elapsed) is zero completes service at t_start, and is processed as a service completion at t_start. For a customer in service whose full requirement is not known, the remaining service time is drawn as described under Input models. Events are then processed in time order while their time is less than t_stop. The state at t_stop is the state after all events before t_stop have been processed.

### Input models

1. **Premium arrivals.** A Poisson process with a piecewise-constant rate. The day is divided into the 16 half-hour periods (period 0 covers minutes 0 to 30 of the day, and so on). Within period p, the Premium calls form a homogeneous Poisson process with rate lambda_P[p] calls per minute, the same on every day. Fit each lambda_P[p] separately by maximum likelihood: the number of Premium arrivals in period p over all days in the data, divided by the total time (number of days times 30 minutes). A window of a period is simulated from the homogeneous process with that period's rate: successive inter-arrival times are independent exponentials with mean 1/lambda_P[p].

2. **Standard arrivals.** The same form as Premium arrivals, with its own rates lambda_S[p] for p = 0 to 15, fitted in the same way from the Standard arrivals.

3. **Independence.** The Premium arrival process, the Standard arrival process and the service requirements are mutually independent.

4. **Service requirements.** Each service requirement is drawn independently from a lognormal distribution with parameters mu and sigma: the requirement is exp(mu + sigma Z), where Z is a standard normal draw. One pair (mu, sigma) applies to all customers, both types, all agents and all periods. Fit by maximum likelihood to all service requirements in the data: mu is the mean of the natural logarithms of the requirements, and sigma is their standard deviation of the natural logarithms with divisor n (not n minus 1).

5. **Remaining service of a customer already in service.** If the full requirement of the customer is not known and its elapsed service time is e, the full requirement X is drawn from the lognormal distribution conditioned on X > e. Draw U uniformly on the interval (F(e), 1), where F is the lognormal cumulative distribution function with the fitted mu and sigma; then X = exp(mu + sigma Phi^-1(U)), where Phi^-1 is the standard normal quantile function. The remaining service time is X minus e.

6. **Random numbers.** All randomness is drawn from the random number generator supplied to the simulation.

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
