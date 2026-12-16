# Task: build a simulation model of a help desk

You are a simulation modeler. Build a discrete-event simulation model of the help desk described below, using the historical data in `data/`. Write the model in `sim/`.

## Rules

- Work **only inside this folder**: `C:\TwinAutoRuns\P01N_L1_replay_rep2\builder`. Do not open, list, search or run anything outside it, for any reason. This includes the parent folder and any sibling folders.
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

### Logic

**Entities and capacity.** Customers arrive at a help desk. There are two servers, Server 1 and Server 2, and one first-come-first-served queue. The system holds at most 8 customers at any time: the customers waiting in the queue plus the customers in service (0, 1 or 2 of them).

**Customer ids.** Every arrival of the period, including an arrival that balks, gets the next id in arrival order (0, 1, 2, …). Customers in the system at the period start have the ids given in the input state, or the default ids (−1, −2, … for the queue, front first; −100 for Server 1's customer; −101 for Server 2's customer).

**Admission (L1).** When a customer arrives at time t, let N be the number of customers in the system just before the arrival (waiting plus in service).
- If N ≥ 8, the customer balks: record a `balk` event at t with that customer's id and server `None`. The customer leaves at once and never returns. It has no `arrive` event.
- If N < 8, the customer is admitted: record an `arrive` event at t with its id and server `None`, and add the customer to the end of the queue. Then apply the start rules below.

**Queue discipline (L2).** The queue is first come, first served. Whenever a server starts a customer, it is the customer at the front of the queue, and that customer is removed from the queue.

**Server 1 start rule (L3).** Server 1 is checked (a) when Server 1 becomes free, that is after its own departure, and (b) when a customer is admitted to the queue. If Server 1 is idle and the queue is not empty, Server 1 starts the front customer at that instant: record a `start` event with that customer's id and server 1. Server 1 never waits while a customer is waiting.

**Server 2 start rule (L4).** Server 2 starts a customer only if, at that moment, at least 3 customers are waiting in the queue (the queue length, not counting customers in service). This check is made only at two triggers: (a) when Server 2 becomes free, that is after its own departure; and (b) when a customer is admitted to the queue, after the Server 1 rule has been applied for that arrival. At a trigger, if Server 2 is idle and at least 3 customers are waiting, Server 2 starts the front customer: record a `start` event with that customer's id and server 2. Otherwise Server 2 stays idle, and the check is not made again until the next trigger.

**Start of a simulated part.** At t_start, after the departures due at t_start have been processed (see below), apply both start checks once to the input state: first the Server 1 rule, then the Server 2 rule, treating t_start as a trigger for each.

**Order of processing at the same instant.** Process events one at a time in increasing time. When several events have the same time, process them in this order: first the departure of Server 1 (if any), then the departure of Server 2 (if any), then the arrivals in id order. After each event, apply the start rules for the triggers that event causes: the Server 1 rule first, then the Server 2 rule.

**Service and departure (timing).** Service is non-preemptive: once a customer has started service, it keeps that server until its service requirement is complete. A customer that starts at time s with service requirement x departs at time s + x. At the departure, record a `depart` event with that customer's id and the server number, leave the system, and make the server free, which is a trigger for that server's start rule. A customer whose remaining service is 0 at t_start departs at t_start, as a departure event processed first at that instant.

**Event window.** Process every event at a time t with t_start ≤ t < t_stop. Events at t_stop or later are not processed; a customer whose departure is at or after t_stop remains in service.

**Outputs over the window [t_start, t_stop).**
- `y1`: mean of (departure time − arrival time) over the customers who depart in the window. The arrival time of a customer who was already in the system at t_start is its arrival time from the input state, which may be negative (relative to the period start). `y1` is NaN if no customer departs in the window.
- `y2`: the total length of the time in the window during which Server 2 holds a customer (from its start until its departure, clipped to the window), divided by (t_stop − t_start).
- `n_balk`: the number of `balk` events in the window.

**Recorded state at t_stop.** The state after every event before t_stop: the queue in queue order with the arrival times of the waiting customers, and for each server either `None` or the customer's arrival time, the service time it has received by t_stop (elapsed, counted up to t_stop), and its full service requirement (total). Every customer in service has its total filled in.

### Input models

1. **Arrivals.** A Poisson process with a rate that is piecewise constant by period of the day. For each period p = 0, …, 15, the arrival rate λ_p (customers per minute) is constant within the period and is the same on every day. Arrivals are independent of the state of the system; balking customers are included in the arrival stream. Family: Poisson process. Parameters: one rate λ_p per period, fitted by maximum likelihood from the arrival times of that period across all days in the data (number of arrivals in period p divided by the total observed minutes of period p). When arrivals are simulated over a window [t_start, t_stop), generate the arrivals of rate λ_p in that window, with independent exponential interarrival times drawn from rng, and number them 0, 1, 2, … from t_start in order. Arrivals before t_start are not generated.

2. **Service requirements.** One lognormal distribution for all customers, both servers, all periods and all days: the service requirement is X = exp(μ + σZ), where Z is a standard normal variable. Parameters: μ (the mean of ln X) and σ (the standard deviation of ln X), one pair for the whole system, fitted by maximum likelihood from the service requirements of all customers in the data, each customer counted once. A service requirement that is not given by `fixed` is drawn from rng when the customer starts service.

3. **Remaining service of a customer already in service at t_start.** If the input total is not given, let e be the elapsed service and F the lognormal cumulative distribution function with the fitted μ and σ (F(0) = 0). Draw U uniformly on (F(e), 1) from rng and set total = F⁻¹(U). This makes total a draw from the service requirement given that it exceeds e. The remaining service is total − e. Record total in the state. This is the only case where the customer's total is drawn at t_start rather than when it starts service.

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
