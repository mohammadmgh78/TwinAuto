# Task: build a simulation model of a help desk

You are a simulation modeler. Build a discrete-event simulation model of the help desk described below, using the historical data in `data/`. Write the model in `sim/`.

## Rules

- Work **only inside this folder**: `C:\TwinAutoRuns\P01C_replay_rep1\builder`. Do not open, list, search or run anything outside it, for any reason. This includes the parent folder and any sibling folders.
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

### Entities and resources

- Customers arrive one at a time to a help desk with two servers, Server 1 and Server 2, and one shared waiting line (the queue).
- Capacity: at most 8 customers in the system, counting the customers waiting in the queue plus the customers in service.
- Service is non-preemptive: once a server starts a customer, it serves that customer to the end of the customer's service requirement and then the customer departs. Each server serves one customer at a time.
- Queue discipline: first-come-first-served. Whenever any server takes a customer from the queue, it takes the customer at the front of the queue (the earliest arrival still waiting).

### Admission (balking)

- When a customer arrives, count the customers in the system (waiting plus in service) just before the arrival, after all departures at the same instant have been processed.
- If that number is 8, the customer balks: they leave immediately, never join the queue, never return, and are recorded with a `balk` event only (no `arrive` event).
- Otherwise (7 or fewer), the customer is admitted: record an `arrive` event and the customer joins the back of the queue. Then apply the server start rules below.

### Server 1 start rule

- Server 1 starts a customer whenever it is idle and the queue is not empty: it takes the front customer of the queue.
- This is checked (a) when a customer joins the queue and (b) when Server 1 finishes a service (its customer departs).

### Server 2 start rule (overflow server)

- Server 2 starts a customer only if it is idle and **at least 3 customers are waiting in the queue at that moment** (customers in service are not counted). It then takes the front customer of the queue.
- This is checked (a) when Server 2 finishes a service (its customer departs) and (b) whenever a customer joins the queue, after Server 1's rule has been applied for that arrival. The number waiting is counted with the newly arrived customer included (if Server 1 did not take that customer).
- It is not checked at any other moment. If fewer than 3 are waiting, Server 2 stays idle, even if customers are waiting and Server 1 is busy.
- Once Server 2 starts a customer it finishes that service, whatever happens to the queue afterwards.

### Order of processing at the same instant

When several events happen at the same time, process them in this order:
1. All departures (service completions) at that time, Server 1 before Server 2. For each departure: record `depart`, free the server, then immediately apply that server's start rule (Server 1: take the front customer if the queue is not empty; Server 2: take the front customer if at least 3 are waiting). A start is recorded at the departure time.
2. Then the arrivals at that time, in arrival order. For each: the admission check, then (if admitted) the `arrive` event, then Server 1's rule, then Server 2's rule.

A customer who arrives to an empty queue with Server 1 idle starts service with Server 1 at the arrival time (zero wait). If both servers are idle, the arriving customer goes to Server 1.

### Day structure

- The day consists of 16 half-hour periods (0–15) of 30 minutes each. The day starts empty (no customers waiting or in service). The state at the end of one period carries over unchanged to the start of the next period within the same day.

### Outputs per period

- `y1`: the mean time in system (departure time minus arrival time, in minutes) of the customers who depart during the period, including customers who arrived in an earlier period; NaN if no customer departs in the period. Balked customers are not included.
- `y2`: the fraction of the period during which Server 2 is busy serving a customer (total time Server 2 is busy within the period divided by the period length).
- `n_balk`: the number of arrivals during the period that balked.

### Input models

**Arrivals.** A non-homogeneous Poisson process with a rate that is constant within each half-hour period and differs between periods: 16 rates, one per period of the day (0–15), the same for every day. Within a period, interarrival times are exponential with that period's rate (equivalently, the number of arrivals in the period is Poisson and the arrival times are independent and uniform over the period). Fit each period's rate as the mean number of recorded arrivals in that period over all days, divided by 30 minutes. Count every recorded arrival, including customers who balked. When simulating part of a period from `t_start`, generate arrivals on `[t_start, t_stop)` with that period's rate.

**Service times.** Independent and identically distributed lognormal service requirements, the same distribution for both servers and for all periods of the day. Fit the two lognormal parameters (mean and standard deviation of the log service time) by maximum likelihood on all recorded service requirements (the `service` field of every period). A new customer starting service draws its service requirement from this lognormal, independently of everything else.

**Customer already in service at `t_start` with unknown total.** If a server's customer has received `elapsed` minutes of service and its total is not given, draw its total service requirement from the fitted lognormal conditioned on being greater than `elapsed` (for example by inverse transform: draw u uniform between F(elapsed) and 1, total = F⁻¹(u), where F is the fitted lognormal CDF); the remaining time is total − elapsed. If `elapsed` is 0, this is an ordinary unconditional draw.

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
