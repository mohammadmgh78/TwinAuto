# Task: build a simulation model of a help desk

You are a simulation modeler. Build a discrete-event simulation model of the help desk described below, using the historical data in `data/`. Write the model in `sim/`.

## Rules

- Work **only inside this folder**: `C:\TwinAutoRuns\P01N_L3_review_rep2\builder`. Do not open, list, search or run anything outside it, for any reason. This includes the parent folder and any sibling folders.
- Put scratch files and test scripts in `tmp/`.
- Use Python with the standard library, numpy, scipy and pandas. Do not install packages.
- In every message you send, list the files you read since your previous message.
- The **System description is authoritative**. It is written by a separate **collector** agent and tells you what to build: the logic and, under *Input models*, the distribution family to use for each stochastic component. Implement the logic exactly as written (capacity, queue discipline, server rules, thresholds), and use exactly the distribution families it names. Do not infer, estimate or correct any part of the logic, and do not choose other distribution families, from `data/history.jsonl` or `data/events.csv`, even if the data seems to disagree with it.
- Use the data only to estimate the parameters of the distributions named under *Input models*. Do not use the event log to check or reconstruct the logic (queue lengths, server start rules, balking rules).
- Ignore any existing code in `sim/` and scripts in `tmp/`; build from this description. Do not take parameter values or rules from them.
- **Whenever you are asked to build or rebuild the model, first read this `CLAUDE.md` file again from disk.** Do not rely on the copy you saw at the start of the session: the collector may have changed the System description since. Compare the current System description, rule by rule and input model by input model, with what your model in `sim/` implements. Update the model to match every difference, then report what changed. If nothing differs, say so explicitly and quote the lines you compared.

## Your job, and what is not your job

You build the model and make it **record what it does** (see *Interface*). A separate validation team tests it. **Do not validate the model yourself.** In particular, do not:

- compute PIT values, ranks or percentiles of the recorded outputs (`y1`, `y2`, `n_balk`) among simulated runs;
- run KS, uniformity, Wasserstein or other goodness-of-fit tests that compare your simulator's outputs with the recorded outputs;
- run the simulator many times per period to compare its output distribution with the history, under any combination of fixed and simulated inputs;
- compare the events your simulator records with the events in `data/events.csv`, or start your simulator from states taken from the event log to see whether it reproduces the log.

You may:

- analyse the data to estimate the parameters of the input models named in the System description only;
- fit those input models and check them against the recorded **inputs** (arrival times, service times). If a named family fits poorly, say so in your report, but do not replace it;
- run your simulator on states and inputs you make up, to debug it: check that it runs, follows the stated rules, and records its events and end state correctly. Do not change the stated logic to make outputs match the history.

Report what you built and why. Leave judging the fit to the validation results.

## System description

The help desk has two servers, Server 1 and Server 2, and one queue. Customers arrive, wait in a single first-come-first-served queue, and are served by one server at a time. Service is non-preemptive.

### Entities, capacity and periods

- The system holds at most 8 customers at any time. The number in the system is the number of waiting customers plus the number being served (on both servers together).
- A day is 16 consecutive periods of 30 minutes, numbered 0 to 15. Times within a period are minutes from the start of that period.
- The number of waiting customers is the length of the queue (customers not yet in service).

### Arrivals and balking

- Every arrival is a customer, including a customer who will balk.
- When a customer arrives at instant t, first process all events that occur before t, and all events at t that come before this arrival (see *Order of processing*). Then:
  - if the number in the system is 8, the customer balks: a `balk` event is recorded at t, the customer leaves at once, never returns, and is counted in `n_balk`. Balking has no other effect;
  - otherwise the customer joins the end of the queue and an `arrive` event is recorded at t. The server rules below are then applied.

### Service

- Once a customer starts service on a server, that service runs to completion on the same server. No customer is interrupted or moved.
- A customer starting service at instant s with service requirement x departs at instant s + x, and the server becomes idle at that instant. The departure is recorded as a `depart` event.

### Server rules

- **Server 1:** whenever Server 1 is idle and the queue is not empty, Server 1 immediately starts service for the customer at the front of the queue.
- **Server 2:** Server 2 starts service for the customer at the front of the queue only if, at that moment, at least 3 customers are waiting in the queue, the front customer included. Server 2 checks this condition:
  - (a) at the instant it becomes idle (when its service completes);
  - (b) at each instant a customer joins the queue while Server 2 is idle.
  If the condition holds, Server 2 starts the front customer. If it does not hold, Server 2 stays idle and the customers remain in the queue. Server 2 never stops a service it has started.
- A customer who joins the queue while Server 1 is idle is started at once by Server 1 (the queue is empty at that moment), so Server 2 does not start it.

### Order of processing

- Events at the same instant are processed in this order: first all service completions (departures), Server 1 before Server 2; then all arrivals, in order of customer id.
- After each event, apply the Server 1 rule, then the Server 2 rule.
- At `t_start`, the events at `t_start` are processed in the same order.

### Outputs over a window [t_start, t_stop)

- The time in system of a customer is its departure time minus its arrival time. For a customer already in the system at `t_start`, the arrival time is the one given in the state.
- `y1`: the mean time in system of the customers who depart in the window; NaN if no customer departs in the window.
- `y2`: the fraction of the window during which Server 2 is serving a customer. This is the total length of time within [t_start, t_stop) during which Server 2 holds a customer (counting service that started before `t_start` and ends after `t_stop`), divided by (t_stop − t_start).
- `n_balk`: the number of balk events in the window.

### Input models

#### Arrival process

- Arrivals form a Poisson process with a piecewise-constant rate. Within period p (p = 0, …, 15), arrivals form a homogeneous Poisson process with rate λ_p per minute. Each of the 16 periods has its own rate λ_p, which is the same on every day.
- Count every arrival, including customers who balk.
- Fit one rate per period p by maximum likelihood, using all days in the data: the number of arrivals in period p divided by the total observed minutes of period p.
- When arrivals are simulated (not fixed), generate them as a Poisson process of rate λ_p starting from `t_start`, with exponential interarrival times; keep only arrival times before 30 minutes. Because the process is memoryless, no arrival before `t_start` needs to be generated. Number the simulated arrivals 0, 1, 2, … from `t_start`.

#### Service times

- Service requirements are lognormal: the requirement X satisfies ln X ~ Normal(m, s²), with parameters m (log-mean) and s (log-standard deviation). The same distribution applies to both servers and to every period. Its mean is exp(m + s²/2).
- Fit m and s by maximum likelihood to all service requirements in the data: m is the mean of the natural logarithms of the service requirements, and s is their standard deviation (the square root of the mean squared deviation of the logarithms from m).
- When a customer starts service and the service requirement is not fixed, draw X from this lognormal distribution.
- A customer in service at `t_start` with `total` not given: its requirement X is drawn from the lognormal distribution conditioned on X being greater than its elapsed service time e at `t_start`. Draw U uniformly from the interval (F(e), 1), where F is the lognormal cumulative distribution function, and set X = F⁻¹(U). Its remaining service time is X − e, and its `total` is X. Do not draw the remaining time independently of e.

## Data (days 1–15)

- `data/history.jsonl`: one line per 30-minute period (16 periods per day, day starts empty). Fields:
  - `day`, `period` (0–15)
  - `state`: the system state at the start of the period (see the interface below)
  - `arrivals`: arrival times within the period, in minutes from the period start, including customers who balked
  - `service`: service requirements (minutes) of the customers who started service during the period, in the order they started
  - `y1`, `y2`, `n_balk`: the recorded outputs (defined below)
- `data/events.csv`: the event log, with columns `day, period, time, event, customer, server`. Events are `arrive`, `balk`, `start`, `depart`; `server` is 1 or 2 for `start` and `depart`. Customer ids are numbered within each period: arrivals of the period are 0, 1, 2, … in order of arrival; customers already in the system at the period start have negative ids (−1, −2, … for the queue, front first; −100 for the customer in Server 1 and −101 for the customer in Server 2).

## Outputs per period

- `y1`: mean time in system (minutes, arrival to departure) of the customers who **depart** during the period, or NaN if none depart
- `y2`: fraction of the period during which Server 2 is busy serving
- `n_balk`: number of arrivals that balked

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
    {'y': (y1, y2), 'n_balk': int}, plus 'events' and 'state' when record=True."""
```

- `params`: a dict returned by `fit()`. If `None`, use the parameters in `sim/params.json`, loaded once at import.
- `state`: the system state at time `t_start`, just before any event at `t_start` is processed: `{'queue': [a, ...], 'servers': [s1, s2], 'ids': ids}`
  - `queue`: arrival times of the waiting customers, in queue order (times are in minutes relative to the **period start**, so they are ≤ `t_start`)
  - `s1`, `s2`: `None` if idle, otherwise `{'arr': a, 'elapsed': e, 'total': s_or_None}`: the customer's arrival time, the service time already received by `t_start`, and the full service requirement. `total` is given only when service is fixed to history; when it is `None`, simulate the remaining service time given the elapsed time. A customer whose `total − elapsed` is 0 departs at `t_start`
  - `ids` (optional): `{'queue': [id, ...], 'servers': [id_or_None, id_or_None]}`, the customer ids of the waiting customers and of the customers in service. If it is missing, use the ids of `events.csv`: −1, −2, … for the queue, front first, −100 for Server 1's customer and −101 for Server 2's
- `period`: period of the day, 0–15
- `fixed`: `{'arrivals': list or None, 'service': list or None}`
  - `arrivals` given: the arrival times of the **whole** period, in minutes from the period start. Use exactly these times instead of simulating arrivals; arrivals before `t_start` are already in `state` and must be skipped. The customer id of an arrival is its position in this list (0, 1, 2, …), as in `events.csv`
  - `service` given: service requirements, in order, for the customers who **start** service at or after `t_start`; if they run out, simulate further ones
  - `None`: simulate that input from your fitted model. Simulated arrivals are numbered 0, 1, 2, … from `t_start`
- `rng`: a `numpy.random.Generator`. Use it for **all** randomness
- `t_start`, `t_stop`: simulate from `t_start` and process every event at a time `t` with `t_start ≤ t < t_stop`. Events exactly at `t_start` are processed (in the order of processing above); events at `t_stop` or later are not. The defaults simulate the whole period
- `y1`, `y2`, `n_balk` are computed over `[t_start, t_stop)`: `y1` from the customers who depart in that window, `y2` as the fraction of the window during which Server 2 is busy
- `record=True`: also return
  - `'events'`: a list of every event processed, in processing order, each as a tuple `(time, event, customer, server)` with `event` one of `'arrive'`, `'balk'`, `'start'`, `'depart'`, `customer` the customer id, and `server` 1 or 2 for `'start'` and `'depart'` and `None` otherwise. Times are relative to the period start, as in `events.csv`. A balking customer has a `'balk'` event and no `'arrive'` event
  - `'state'`: the state at `t_stop` (after every event before `t_stop`), in the same format as the input `state` including `'ids'`, with `elapsed` measured up to `t_stop` and `total` filled in for every customer in service

The simulator must not read files at call time beyond what it loads once at import (for example `sim/params.json`). It must not read `data/` at call time.

## How you will work

You work in rounds. When you have a version ready, end your message with a line `READY FOR REVIEW` and a short summary of what you built or changed.

After each `READY FOR REVIEW`, a separate validation team tests your simulator against the historical data (days 1–15). It checks the logic by starting your simulator in the recorded state before every recorded event and comparing what it does with what happened, and it checks the input models statistically. **The results go to the collector, not to you.** The collector decides whether the System description needs to change. When it has changed, you will be asked to build again; read this file from disk and update your model to match the new description.
