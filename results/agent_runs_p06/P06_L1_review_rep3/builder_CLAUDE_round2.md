# Task: build a simulation model of a call centre

You are a simulation modeler. Build a discrete-event simulation model of the call centre described below, using the historical data in `data/`. Write the model in `sim/`.

## Rules

- Work **only inside this folder**: `C:\TwinAutoRuns\P06_L1_review_rep3\builder`. Do not open, list, search or run anything outside it, for any reason. This includes the parent folder and any sibling folders.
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

### Entities and resources

- Two customer types: **Premium (P)** and **Standard (S)**.
- Three agents, numbered 1, 2 and 3. An agent serves at most one customer at a time. Service is non-preemptive: once started, a customer keeps its agent until its service requirement is complete.
- One waiting queue with no limit on its length. Nobody leaves the queue or hangs up.
- Service requirements have the same distribution for both types and for all agents.

### Arrivals and the start of service

- A customer who arrives when at least one agent is idle starts service at once, with the lowest-numbered idle agent.
- A customer who arrives when all three agents are busy joins the end of the queue.
- Service starts for a customer at the instant it is taken from the queue or from an arrival; its waiting time is the start time minus its arrival time.

### Dispatch rule (when an agent becomes free)

When an agent's customer departs at time `t` and the queue is not empty, the agent takes one customer from the queue by the following rule. Let `S*` be the Standard customer in the queue who arrived earliest, and `P*` the Premium customer in the queue who arrived earliest. Let `w(c) = t − arrival(c)` be the time the customer has waited at `t`. Let `n_S` be the number of Standard customers in the queue at `t`, counting `S*` (the departing customer is not in the queue).

1. If `S*` exists and `w(S*) ≥ 5 − 0.5 · n_S` minutes, the agent takes `S*`. The threshold is computed from `n_S` at the instant of dispatch; it is not fixed at 5 minutes. Note that it may be 0 or negative when `n_S` is 10 or more, in which case the condition is always true.
2. Otherwise, if `P*` exists, the agent takes `P*`.
3. Otherwise, if `S*` exists, the agent takes `S*`.

If the queue is empty, the agent becomes idle. The rule is checked only at the instants an agent becomes free. Nothing else is triggered by the passage of time: a waiting Standard customer whose wait reaches the threshold does not interrupt anything, and is taken only when an agent next becomes free and rule 1 applies at that instant.

Since an arrival that finds an idle agent starts at once, the queue is non-empty only while all three agents are busy.

### Order of processing at the same instant

Process all events at one instant `t` in this order:

1. **Departures** due at `t`, one by one, in agent-number order (agent 1, then 2, then 3). When a departing agent becomes free, apply the dispatch rule above at `t`. The rule sees the queue as it stands after the previous departures at `t` were processed.
2. **Arrivals** due at `t`, in order of time; if a Premium and a Standard arrive at the same instant, the Premium is processed first. Each arrival follows the arrival rule above, so it sees the agents' state after step 1.

An arrival at `t` joins the queue only if no agent is idle after step 1.

### Outputs

For the window `[t_start, t_stop)` of a simulated period:

- `y1` = the mean waiting time (start of service minus arrival, in minutes) of the Premium customers whose service **starts** at a time in `[t_start, t_stop)`. Customers who were already waiting at `t_start` count, with their own arrival times. If no such customer exists, `y1` is NaN.
- `y2` = the same for Standard customers.

A service start exactly at `t_stop` is not in the window, since events at `t_stop` are not processed.

### Input models

1. **Arrivals of each type.** Premium and Standard calls form two independent Poisson processes. Within each half-hour period the rate is constant, and it depends only on the period of the day (0 to 15), separately for each type. So for type `X` and period `k`, the arrival rate `λ[X][k]` is a constant rate in calls per minute, and the arrivals of that type in the period are the points of a homogeneous Poisson process of rate `λ[X][k]` on `[0, 30)` minutes from the period start. The two types are drawn independently of each other and of the service times.
   - Family: Poisson, with one rate per period of the day and per type (16 × 2 rates).
   - Fitting: `λ[X][k]` = (total number of type-`X` arrivals recorded in period `k` over all days in the data folder) ÷ (30 × number of days in the data folder that contain period `k`).

2. **Service requirements.** Every service requirement is drawn from one lognormal distribution, the same for both types, for all agents and for all periods of the day. The requirement is drawn when a customer starts service, unless the requirement is given (see the interface).
   - Family: lognormal with no location shift (no threshold): `X = exp(μ + σ·Z)`, `Z` standard normal. The parameters are the same for all periods of the day.
   - Fitting: `μ` and `σ` are the mean and the standard deviation (with divisor n) of `ln(service requirement)` over all service requirements in the data folder, both types pooled.

3. **Remaining service of a customer already in service at `t_start`** (`total` is `None` in the state). Let `e` be its elapsed service time at `t_start`. Its full requirement is lognormal (as in 2) conditioned on exceeding `e`. Draw `u` uniformly on `(F(e), 1)`, where `F` is the lognormal distribution function with the fitted `μ` and `σ`; set `X = F⁻¹(u)` and the remaining service time to `X − e`. This must be drawn from `rng` only, and it is the only way the remaining service of such a customer is drawn. A customer in service whose `total − elapsed` is given uses that value.

All randomness is drawn from the `rng` passed to the simulator.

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
