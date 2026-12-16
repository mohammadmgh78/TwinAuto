# Task: build a simulation model of a call centre

You are a simulation modeler. Build a discrete-event simulation model of the call centre described below, using the historical data in `data/`. Write the model in `sim/`.

## Rules

- Work **only inside this folder**: `C:\TwinAutoRuns\P06_L2_review_rep3\builder`. Do not open, list, search or run anything outside it, for any reason. This includes the parent folder and any sibling folders.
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

Time is in minutes. A day has 16 periods of 30 minutes each (periods 0 to 15), and the system state carries from one period to the next.

### Entities and resources

- Customers have one of two types: Premium (P) and Standard (S).
- There are three agents, numbered 1, 2 and 3. Each agent is either idle or serving exactly one customer.
- There is one waiting queue, with no limit. Customers never leave the queue without service. Each waiting customer keeps the arrival time and the type it had when it joined.

### Arrivals

- Premium and Standard customers arrive as two independent streams (see Input models).
- When a customer of either type arrives at time t:
  1. if at least one agent is idle, the customer starts service at time t with the lowest-numbered idle agent;
  2. otherwise the customer joins the end of the queue.
- The queue is always in order of arrival time.

### Agents becoming free and choice of the next customer

- When a customer finishes service at time t, it leaves the system and its agent becomes free at time t.
- If the queue is empty, the agent stays idle.
- If the queue is not empty, the agent takes one waiting customer at time t, using these rules in order:
  1. Let S* be the Standard customer in the queue who arrived earliest, and let N_S be the number of Standard customers in the queue (S* included). If S* exists and (t minus the arrival time of S*) plus N_S / 2 is at least 5, the agent takes S*.
  2. Otherwise, if at least one Premium customer is in the queue, the agent takes the Premium customer who arrived earliest.
  3. Otherwise (no Premium customer is in the queue), the agent takes S* (if there is no Standard customer either, the queue is empty and the rule does not apply).
- The customer taken leaves the queue and starts service at time t with this agent.
- These rules are checked only at the moment an agent becomes free. Waiting customers are not reordered or re-examined at any other time.

### Service

- Service is non-preemptive. Once started, a service is not interrupted; the customer keeps its agent until its service is complete.
- The service requirement of a customer is fixed when its service starts (see Input models). The customer departs at its start time plus its requirement, and its agent becomes free at that instant.
- Service requirements do not depend on the customer's type or on the agent.

### Order of processing at the same instant

- At any one instant, all departures are processed before any arrival. Departures are processed in order of agent number (1, then 2, then 3). Each departure frees its agent and applies the rules above to the queue as it stands at that point.
- Arrivals at that instant are processed after all departures. A Premium arrival is processed before a Standard arrival at the same instant; arrivals of the same type are processed in order of arrival.
- Events at the start instant of a simulated window are processed; events at the stop instant are not.

### Initial state of a simulated window

- Customers already in the system at the start of a window keep their arrival times and types, and the rules above apply to them exactly as if they had been in the system all along.
- A customer already in service at the start of the window has a remaining service time equal to its service requirement minus the service already received. If its requirement is given, use it. Otherwise draw the remaining service time as described under Input models. If the remaining time is 0, the customer departs at the start of the window.

### Outputs

- For a window [t_start, t_stop) within a period, y1 is the mean of (start of service minus arrival time) over the Premium customers whose service starts at a time t with t_start ≤ t < t_stop. y1 is NaN if there are none.
- y2 is the same quantity for Standard customers.
- Waits are measured from the original arrival time, so a customer already in the queue at the start of the window may have waited longer than the window.

### Input models

1. **Premium arrivals.** A Poisson process whose rate is piecewise constant over the period of the day. For each period index p = 0, ..., 15 there is one rate λP_p, in customers per minute, which is the same on every day. Within period p, Premium arrivals form a homogeneous Poisson process of rate λP_p (exponentially distributed interarrival times), independent of Standard arrivals, of service and of the state of the system. To simulate the arrivals of a window, generate Premium arrivals from t_start onward at rate λP_p, keeping those before t_stop.
   Fit: λP_p = (number of Premium arrivals in period p summed over all days in the data) / (30 × number of days in the data). A period with no arrivals has rate 0.
2. **Standard arrivals.** The same form as Premium arrivals, with its own rate λS_p for each period p, fitted in the same way from the Standard arrivals.
3. **Service requirements.** A lognormal distribution, the same for both types and all three agents, and the same at every time of the day and on every day. A requirement X is lognormal with parameters m and s: ln X is normal with mean m and standard deviation s. The mean of X is exp(m + s²/2), about 3.0 minutes.
   Fit: m = the mean of ln(x) and s = the sample standard deviation of ln(x), where x runs over every value in the `service` lists of all periods in the data (each customer's requirement counted once; do not add in the service totals given in the states, which are the same customers and would be counted twice).
   Each new service requirement is drawn from this lognormal distribution when its service starts.
4. **Remaining service of a customer already in service** whose requirement is not given. The lognormal distribution has memory, so draw the remaining time from the lognormal distribution conditioned on exceeding the elapsed service time e: the requirement X is drawn with X > e, with probability proportional to the lognormal density on (e, ∞), and the remaining time is X minus e. Its distribution does not depend on anything else in the system.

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
