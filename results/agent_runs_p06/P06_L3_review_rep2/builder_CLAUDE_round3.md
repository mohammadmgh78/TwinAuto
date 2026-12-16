# Task: build a simulation model of a call centre

You are a simulation modeler. Build a discrete-event simulation model of the call centre described below, using the historical data in `data/`. Write the model in `sim/`.

## Rules

- Work **only inside this folder**: `C:\TwinAutoRuns\P06_L3_review_rep2\builder`. Do not open, list, search or run anything outside it, for any reason. This includes the parent folder and any sibling folders.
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

- Two customer types: Premium (P) and Standard (S). Each customer has a type, an arrival time, and a service requirement (minutes), which is drawn when the customer starts service.
- Three agents, numbered 1, 2 and 3. One waiting queue with no limit. Customers never hang up and never leave the queue before service starts.
- The queue is ordered by arrival time, earliest first. A waiting customer keeps its arrival time until it starts service.
- Service is non-preemptive: a customer who starts service stays with the same agent until its service requirement is complete.

### Event processing and order

- Events are arrivals and service completions. Process them in order of time.
- Events at the same instant are processed in this order: first all service completions, one agent at a time in increasing agent number, each one fully handled (including the completion rule below) before the next; then all arrivals at that instant in order of arrival, a Premium customer before a Standard customer if both arrive at the same time.
- At the start of a simulated window (t_start), completions at exactly t_start are processed first, then arrivals at exactly t_start, in the same order.

### Arrival rule

When a customer arrives at time t:
- if at least one agent is free, the customer starts service at time t with the lowest-numbered free agent;
- otherwise the customer joins the end of the queue.

### Completion rule (which customer an agent takes)

When an agent completes service at time t, the agent becomes free.
- If the queue is empty, the agent stays idle.
- If the queue is not empty, the agent takes exactly one waiting customer, as follows.
  - Let S* be the Standard customer who has waited longest (the waiting Standard customer with the earliest arrival time), if any Standard customer is waiting. Let P* be the Premium customer who arrived earliest among the waiting Premium customers, if any.
  - **Case A: no Premium customer is waiting.** Take S*. (Only Standard customers are waiting, so S* exists.) No random draw is made.
  - **Case B: no Standard customer is waiting.** Take P*. No random draw is made.
  - **Case C: both types are waiting.** Let w = t − (arrival time of S*), the time S* has waited at time t. Draw one uniform random number U in [0, 1) from `rng`. Take S* if U < p(w), otherwise take P*. The probability p(w) is given by the table below. Each completion in Case C makes exactly one draw.

  Table of p(w), by the waiting time w of S* in minutes (intervals include the lower bound and exclude the upper bound):

  | w (minutes) | p(w) |
  |---|---|
  | w < 2.5 | 0 |
  | 2.5 ≤ w < 3.0 | 0.05 |
  | 3.0 ≤ w < 3.25 | 0.09 |
  | 3.25 ≤ w < 3.5 | 0.16 |
  | 3.5 ≤ w < 3.75 | 0.60 |
  | 3.75 ≤ w < 4.0 | 0.52 |
  | 4.0 ≤ w < 4.25 | 0.84 |
  | 4.25 ≤ w < 4.5 | 0.84 |
  | w ≥ 4.5 | 1 |

- The chosen customer starts service at time t with the agent that became free. Its service requirement is drawn as described under Input models, and its completion event is scheduled at t plus that requirement.
- Waiting times are measured at the current time t of the completion.
- The completion rule runs at every service completion, so no agent is idle while customers are waiting.

### Outputs

For the window [t_start, t_stop):
- y1 = the mean of (start-of-service time − arrival time) over the Premium customers whose start-of-service time t satisfies t_start ≤ t < t_stop. It is NaN if there are none.
- y2 = the same quantity over the Standard customers.
- A customer who starts service at its arrival instant has waiting time 0. A customer counted in y1 or y2 may have arrived before t_start.

### Input models

1. **Arrivals of each type.** Premium arrivals and Standard arrivals are two independent Poisson processes. Family: homogeneous Poisson process. The rate depends only on the customer type and on the half-hour period p (p = 0 to 15): each pair (type, p) has one constant rate λ(type, p), in arrivals per minute, constant over the 30 minutes of period p.
   - Fit: one rate per (type, p), by maximum likelihood: the number of arrivals of that type recorded in period p over all days, divided by the total number of minutes that period p covers over all days.
   - Simulate: when arrivals are simulated, draw exponential gaps with the rate of the period in which the gap starts, starting from t_start. Arrivals at times t_start ≤ t < t_stop are the simulated arrivals. Because the process is memoryless, no earlier arrival needs to be remembered.

2. **Service requirements.** Family: lognormal distribution. A service requirement X (minutes) is lognormal: ln X is normal with mean m and standard deviation s. The same (m, s) applies to Premium and Standard customers, to all three agents, and to all periods of the day; it does not vary by period.
   - Fit: m and s by maximum likelihood from all recorded service requirements over all days: m is the mean of their natural logarithms and s is their standard deviation of natural logarithms (the maximum-likelihood form, with divisor n).
   - Simulate: when a customer starts service, draw its service requirement X independently from this lognormal distribution.

3. **Customers already in service at t_start.** For a customer with total given in the state, its service ends at t_start + (total − elapsed); if that is 0, it departs at t_start. For a customer with total None, the customer is still in service at t_start, so its requirement X exceeds its elapsed service e. Draw the total requirement from the lognormal distribution conditioned on X > e: let F be the fitted lognormal cumulative distribution function, draw U uniformly between F(e) and 1, and set total = F⁻¹(U). Its service ends at t_start + (total − e). If e is 0, this is an unconditional draw.

4. **Fixed service requirements.** When a list of service requirements is given, the k-th customer to start service at or after t_start takes the k-th value of the list. When the list runs out, draw further requirements from the lognormal distribution in item 2.

5. **Choice draws (Case C of the completion rule).** One uniform draw per Case C completion, from `rng`, used only to compare with p(w). No other random draw is tied to the choice.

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
