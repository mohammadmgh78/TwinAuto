# Task: build a simulation model of a call centre

You are a simulation modeler. Build a discrete-event simulation model of the call centre described below, using the historical data in `data/`. Write the model in `sim/`.

## Rules

- Work **only inside this folder**: `C:\TwinAutoRuns\P06_L2_replay_rep1\builder`. Do not open, list, search or run anything outside it, for any reason. This includes the parent folder and any sibling folders.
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

**Entities.** Two customer types: Premium (P) and Standard (S). Three agents, numbered 1, 2 and 3. One waiting queue with no limit on its length; nobody leaves without being served. Service is non-preemptive: once a service starts it runs to completion.

**Arrivals.** Premium and Standard customers arrive according to the input models below, independently of each other. Each arrival joins the system at its arrival time. If a Premium and a Standard customer arrive at the same instant, the Premium customer is processed first.

**Arrival handling.** When a customer arrives:
- if at least one agent is idle, the customer starts service at once, with the lowest-numbered idle agent;
- otherwise the customer joins the end of the queue.

**Service.** When a customer starts service at time t with agent a, a service requirement is drawn (see Input models). Agent a is busy until t plus that requirement. At that time (the departure) the customer leaves and agent a becomes free. The service requirement does not depend on the customer's type or on the agent.

**Choice of the next customer.** When an agent becomes free at time t (at a departure) and the queue is not empty, the agent takes one waiting customer, using the first of these rules that applies:
1. The Standard customer who has waited longest, if that customer's waiting time at time t, w = t minus its arrival time, satisfies w ≥ 5 − 0.5 × n_S, where n_S is the number of Standard customers waiting at time t, counting the customer itself (n_S is taken before that customer is removed from the queue). The threshold 5 − 0.5 × n_S is never negative: when n_S is 10 or more, this condition always holds. "Waited longest" means the waiting Standard customer with the earliest arrival time.
2. Otherwise, the Premium customer who has waited longest (the waiting Premium customer with the earliest arrival time).
3. Otherwise (no Premium customer is waiting), the Standard customer who has waited longest.

The customer taken starts service at time t with that agent. If the queue is empty, the agent becomes idle.

The queue is ordered by arrival time. Customers with equal arrival times are ordered by the order in which they were processed (Premium before Standard, and earlier processing first).

**Order of processing at the same instant.** Process the events at one time t in this order:
(a) departures, one at a time in increasing agent number. Each departure frees its agent; if the queue is not empty, the choice rule above is applied before the next departure is processed;
(b) arrivals, one at a time, Premium before Standard. Each arrival is handled completely (it starts service or joins the queue) before the next arrival is processed.

**Customers present at the start of a window.** Waiting customers keep their arrival times, which may lie before the start of the period; their waiting time is measured from their arrival time. A customer in service at the start of the window has received some service already (elapsed time e). If its total service requirement is known, it departs when the total requirement has been completed, that is, after (total minus e). If its total requirement is not known, its remaining service time is drawn from the service distribution conditioned on the requirement exceeding e (see Input models).

**Outputs.** For the simulated window:
- y1 = the mean of (start-of-service time minus arrival time) over the Premium customers who start service in the window; NaN if no Premium customer starts service in the window;
- y2 = the same quantity for Standard customers.

The start-of-service time of a customer is the time at which an agent takes it: its arrival time if it starts at once, otherwise the time t at which the agent became free.

Time is measured in minutes from the start of the period, and a period lasts 30 minutes.

### Input models

1. **Premium arrivals.** A Poisson process whose rate is constant within each half-hour period and the same on every day. Family: Poisson process (exponential inter-arrival times). Parameters: 16 rates, one per period p = 0, 1, ..., 15, in calls per minute. Fit each rate by maximum likelihood: the number of Premium arrivals in period p summed over all days, divided by (number of days times 30). The number of days is the number of distinct values of `day` in the history file. When arrivals are to be simulated for a window that starts at t_start within period p, generate them as a Poisson process of rate λ_p (the Premium rate of period p) starting at t_start and running to the end of the period at 30 minutes. By the memoryless property this is the same as continuing the process from t_start.

2. **Standard arrivals.** Exactly as for Premium arrivals, with its own 16 rates λ_p for the Standard customers. The Standard arrival process is independent of the Premium arrival process.

3. **Service requirements.** A lognormal distribution: the natural logarithm of a service requirement (in minutes) is normal with mean μ and standard deviation σ. The same distribution applies to both types, to all three agents and to all periods of the day; the parameters do not vary over the day. Fit μ and σ by maximum likelihood: μ is the mean, and σ the standard deviation with divisor n, of the natural logarithms of all recorded service requirements, over all periods and both types. Each service requirement drawn for a customer that starts service is a fresh draw from this lognormal distribution. For a customer in service whose total requirement is not known, with elapsed service e > 0 at the start of the window, the remaining service time is drawn from the lognormal distribution conditioned on exceeding e: with F the lognormal cumulative distribution function (fitted μ and σ), draw U uniformly on (0, 1), set X = F⁻¹(F(e) + U × (1 − F(e))), and the remaining service time is X − e.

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
