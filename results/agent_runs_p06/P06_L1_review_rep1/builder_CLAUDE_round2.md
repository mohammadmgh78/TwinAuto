# Task: build a simulation model of a call centre

You are a simulation modeler. Build a discrete-event simulation model of the call centre described below, using the historical data in `data/`. Write the model in `sim/`.

## Rules

- Work **only inside this folder**: `C:\TwinAutoRuns\P06_L1_review_rep1\builder`. Do not open, list, search or run anything outside it, for any reason. This includes the parent folder and any sibling folders.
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

**Entities.** Two customer types: Premium (P) and Standard (S). Three agents, numbered 1, 2 and 3. One waiting queue with no limit on its length. Customers never leave the queue and nobody hangs up. Each agent is either idle or serving exactly one customer.

**Arrival.** When a customer calls at time t:
1. If at least one agent is idle, the customer starts service at time t with the lowest-numbered idle agent.
2. Otherwise the customer joins the back of the queue.

**Service.** Service is non-preemptive. The service requirement of a customer does not depend on its type or on the agent that serves it. A customer that starts service at time t with requirement s departs at time t + s, and its agent becomes free at that moment.

**Choice of customer by a free agent.** When an agent becomes free at time t (a departure) and the queue is not empty, the agent takes one customer from the queue by the following rules, checked in this order:
1. Let n_S be the number of Standard customers in the queue at time t, counting the earliest-arrived one (the moment before the chosen customer leaves the queue). If the Standard customer who has waited longest (the earliest-arrived Standard customer in the queue) has waited at least 5 − 0.5 × n_S minutes at time t, that is t minus its arrival time is at least 5 − 0.5 × n_S, take that Standard customer. The threshold therefore falls by 0.5 minutes for each further Standard customer waiting: 4.5 minutes with one, 3 minutes with four, 2 minutes with six, and 0 or less with ten or more, when the test is always met.
2. Otherwise, if at least one Premium customer is waiting, take the Premium customer who has waited longest (the earliest-arrived Premium customer in the queue).
3. Otherwise take the Standard customer who has waited longest (the earliest-arrived Standard customer in the queue).

The taken customer leaves the queue and starts service at time t with this agent. If the queue is empty, the agent becomes idle. An agent takes customers only at the moment it becomes free; it does not take anything at any other time. The rules are the same whichever agent becomes free.

**Order of processing.** Events are processed in order of time. Events at the same time are processed in this order: first departures, in increasing order of agent number; then arrivals, Premium before Standard when both are at the same time, and in order of arrival otherwise. A customer arriving at the same time as a departure therefore sees the agent state after that departure has been processed.

**Start from a given state.** The simulation begins at time t_start with the queue and the agents as given in the state. Waiting customers keep their arrival times and are served by the rules above. A customer in service whose requirement is known departs at time t_start + (requirement − elapsed service). A customer in service whose requirement is not known has its remaining service drawn as described under Input models. A customer whose remaining service is zero departs at t_start.

**Time.** All times are in minutes from the start of the 30-minute period. A period covers the interval from 0 to 30 minutes.

**Outputs.** The wait of a customer is the time at which its service starts minus its arrival time, in minutes. For a window [t_start, t_stop):
- y1 is the mean wait of the Premium customers whose service starts at a time t with t_start ≤ t < t_stop, or NaN if there are none;
- y2 is the same for Standard customers.

Customers whose service started before t_start are not counted. A customer who is waiting at t_start is counted only if its service starts inside the window, and its wait is measured from its original arrival time.

### Input models

**1. Arrivals of each type.** Premium and Standard calls are independent. For each type separately, calls form a Poisson process whose rate is constant within each of the 16 half-hour periods of the day. There is one rate per type and per period, in calls per minute, fitted separately for each of the 32 combinations. To simulate the arrivals of a type in a window [t_start, t_stop) inside period p, draw exponential inter-arrival times with rate equal to that type's rate for period p, starting from t_start. For a Poisson process the next arrival after t_start does not depend on earlier arrivals, so the earlier arrivals need not be known.

Fit: for each type and period, the rate is the total number of arrivals of that type in that period over all days in the data, divided by (number of distinct days in the data × 30 minutes). This is the maximum-likelihood estimate of a Poisson rate.

**2. Service requirements.** All customers, of both types and at all agents, have service requirements from one lognormal distribution: the requirement is X = exp(μ + σZ), where Z is a standard normal variable. There is one pair (μ, σ) for all customers; it does not vary by period, type or agent. Fit μ and σ by maximum likelihood to the service requirements in the data: μ is the mean of the logarithms of the requirements and σ is their standard deviation (divisor n) of the logarithms. A requirement is drawn when a customer starts service, unless the requirement is given.

**3. Remaining service of a customer already in service at t_start (requirement not given).** Let e be the service already received (elapsed), and let Φ be the standard normal distribution function. Compute z_e = (ln e − μ) / σ; if e is 0, z_e is minus infinity and Φ(−z_e) is 1. Draw U uniformly on (0, 1) from rng and set Z = −Φ⁻¹(U · Φ(−z_e)). The total requirement is X = exp(μ + σZ), which is the lognormal requirement conditioned on exceeding e. The remaining service is X − e, and the customer departs at t_start + (X − e). Use the same fitted μ and σ as in item 2.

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
