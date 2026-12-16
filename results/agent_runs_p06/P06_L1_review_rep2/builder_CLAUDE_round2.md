# Task: build a simulation model of a call centre

You are a simulation modeler. Build a discrete-event simulation model of the call centre described below, using the historical data in `data/`. Write the model in `sim/`.

## Rules

- Work **only inside this folder**: `C:\TwinAutoRuns\P06_L1_review_rep2\builder`. Do not open, list, search or run anything outside it, for any reason. This includes the parent folder and any sibling folders.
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

**Entities and resources.** Customers are of two types: Premium (P) and Standard (S). There are three agents, numbered 1, 2 and 3, and one waiting queue with no limit on its length. Nobody hangs up: a customer who joins the queue stays until served.

**Arrivals.** Each arriving customer, of either type, is handled at its arrival instant as follows:
- If at least one agent is idle, the customer starts service at once with the lowest-numbered idle agent.
- Otherwise the customer joins the end of the queue.

The queue is kept in order of arrival.

**Service.** Service is non-preemptive and the same for both types and all agents. When a customer starts service at time t with an agent, its service requirement is drawn (see *Input models*). The agent is busy until t plus that requirement; at that time the customer departs and the agent becomes idle.

**Choosing the next customer.** When an agent becomes idle at time t and the queue is not empty, the agent immediately takes one waiting customer, chosen by these rules, applied in order:
1. Let S\* be the Standard customer who has waited longest (the earliest-arrived waiting Standard customer), and let nS be the number of Standard customers waiting at time t, including S\*. If S\* exists and (t minus the arrival time of S\*) plus 0.5 × nS is at least 5, the agent takes S\*.
2. Otherwise, if at least one Premium customer is waiting, the agent takes the Premium customer who has waited longest (the earliest-arrived waiting Premium customer).
3. Otherwise (no Premium customer is waiting), the agent takes the Standard customer who has waited longest.

The customer taken starts service at time t with this agent. If the queue is empty, the agent stays idle.

**When the rules are checked.** The rules above are applied only at the instant an agent becomes idle while the queue is not empty. Waiting customers are never reconsidered at any other instant. As a consequence, no agent is idle while a customer is waiting in the queue.

**Order of processing at the same instant.** All events at the same time t are processed in this order:
- (a) service completions at time t, in increasing agent number; each freed agent applies the choosing rules above, so it may take a customer from the queue at once;
- (b) arrivals at time t; if a Premium and a Standard customer arrive at the same time, the Premium is processed first; each arrival is handled as described under *Arrivals*.

Events at time t are processed before any event at a later time. Customers in the queue at the same time and of the same type are ordered by their arrival, and a tie in arrival time is broken by the customer's id (lower id first).

**Outputs.** The wait of a customer is the time at which it starts service minus its arrival time. For a simulated window [t_start, t_stop):
- `y1` is the mean wait of the Premium customers who start service at a time t with t_start ≤ t < t_stop. It is NaN if there are none.
- `y2` is the same quantity for the Standard customers.

Customers who started service before t_start (including those already in service in the input state) are not counted. Customers who are waiting in the input state and start service within the window are counted, with their arrival times as given in the state.

### Input models

**1. Arrivals (one process per type, independent of each other).** Premium arrivals and Standard arrivals form two independent Poisson processes with rates that change between the 16 half-hour periods of the day but are constant within a period. For each type and each period p (0 to 15) there is one rate λ(type, p) in arrivals per minute, the same on every day. The rate does not depend on the state of the system.
- Fit: λ(type, p) = (number of arrivals of that type in period p, summed over all days in the data) / (number of days × 30). This is the maximum likelihood estimate of a Poisson rate.
- Simulation: over the simulated part of the period, [t_start, t_stop) intersected with [0, 30), generate the arrival times of each type as a homogeneous Poisson process with rate λ(type, p). Successive interarrival gaps are independent exponential variables with mean 1/λ, and the first gap is measured from t_start. No arrivals are generated before t_start. If the rate is zero, there are no arrivals of that type in the period.
- If `fixed` supplies the arrival times of a type, use those times and draw nothing for that type.

**2. Service requirement (all customers, both types, all agents).** Each service requirement X is lognormal: X = exp(μ + σZ), where Z is a standard normal variable. There is one pair (μ, σ) for all customers. It does not depend on the customer's type, the agent, the period or the time of day. A requirement is drawn once for each customer, at the moment the customer starts service.
- Fit: μ = mean of ln(s) and σ = the standard deviation of ln(s) with divisor n (the maximum likelihood estimates), where s runs over all service requirements in the `service` lists of the data (each customer that started service counted once).

**3. Remaining service of a customer already in service at t_start.** For a customer in the input state with `total` = None and elapsed time e, the remaining requirement is drawn from the lognormal distribution conditioned on the requirement exceeding e, and it is the requirement minus e. Method, using one uniform draw U from `rng`:
- if e > 0, let F = Φ((ln e − μ) / σ), where Φ is the standard normal distribution function; if e ≤ 0, let F = 0;
- let X = exp(μ + σ · Φ⁻¹(F + (1 − F) · U));
- the remaining requirement is X − e.

If `total` is given in the state, the remaining requirement is total minus elapsed, and no draw is made.

**Randomness.** All random draws use the `rng` passed to the simulator.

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
