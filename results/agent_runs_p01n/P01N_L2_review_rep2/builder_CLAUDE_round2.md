# Task: build a simulation model of a help desk

You are a simulation modeler. Build a discrete-event simulation model of the help desk described below, using the historical data in `data/`. Write the model in `sim/`.

## Rules

- Work **only inside this folder**: `C:\TwinAutoRuns\P01N_L2_review_rep2\builder`. Do not open, list, search or run anything outside it, for any reason. This includes the parent folder and any sibling folders.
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

Time is measured in minutes from the start of the period, which lasts 30 minutes (period 0 to 15 of the day).

**Entities and capacity.** Customers arrive at a help desk with two servers, Server 1 and Server 2, and one waiting queue. The queue is first come, first served. At most 8 customers may be in the system at any time. The system holds the customers waiting in the queue plus the customers in service at Server 1 and Server 2 together.

**Balking.** When a customer arrives and 8 customers are already in the system, the customer balks: a `balk` event is recorded at its arrival time, it does not join the queue, and it never returns. Otherwise the customer joins the end of the queue and an `arrive` event is recorded. A balking customer is still an arrival: it takes a customer id in the arrival numbering.

**Service.** Service is non-preemptive. A customer that starts service at a server stays at that server until its service is complete, and then departs. The service requirement of each customer is set when its service starts (see Input models).

**Dispatch rule.** One application of the dispatch rule does the following, in this order:

1. If Server 1 is idle and the queue is not empty, the customer at the front of the queue leaves the queue and starts service at Server 1.
2. If Server 2 is idle and the queue holds at least 3 customers when counted after step 1 (the customer at the front of the queue is included in this count), the customer at the front of the queue leaves the queue and starts service at Server 2. Otherwise Server 2 stays idle.

Once a customer has started service at Server 2 it is served to completion, whatever the queue length becomes.

The dispatch rule is applied: (a) once to the starting state, before any event at t_start is processed; (b) after each departure; (c) after each arrival that joins the queue.

**Order of processing.** Events are processed in time order. Events at the same time t are processed in this order:

1. first, all departures at time t, Server 1 before Server 2, each followed by the dispatch rule;
2. then, all arrivals at time t, in order of arrival; each one either balks or joins the queue (and, if it joins, the dispatch rule is applied).

A customer who departs at time t frees its server before any arrival at time t is considered. Each start of service is recorded as a `start` event at the time it happens, in processing order.

**Simulated window.** Process the events with t_start ≤ t < t_stop, in order. Events at t_stop or later are not processed. Arrivals before t_start are not processed: they are already in the starting state or are before the window.

**Starting state.** Take the queue, the servers and the ids as given. Before any event at t_start is processed, apply the dispatch rule once (a) above; for a consistent state this changes nothing. A customer in service at Server k with elapsed time e and total T started service at time t_start − e. If T is given, its departure time is t_start + (T − e). If T is None, draw its total T from the conditional service distribution given T > e (see Input models 3); its departure time is t_start + (T − e). A customer with T − e = 0 departs at t_start.

**Arrivals.** If the arrival list is given, use exactly those times; the id of each arrival is its position in the list (0, 1, 2, …). If it is None, generate arrivals from the arrival process (see Input models) in [t_start, t_stop), numbered 0, 1, 2, … in order of arrival from t_start.

**Service requirements.** A customer that starts service at or after t_start gets its service requirement as follows. If a service list is given, the k-th such customer, in order of start, gets the k-th item of the list; when the list runs out, draw from the service distribution. If the service list is None, draw from the service distribution.

**Customer ids.** Use the ids given in the starting state. If none are given, use the numbering of the event log: −1, −2, … for the waiting customers, front first; −100 for the customer at Server 1 and −101 for the customer at Server 2.

**Recording.** If record is true, return the list of every event processed, in processing order, as tuples (time, event, customer, server), with time measured from the period start, event one of `arrive`, `balk`, `start`, `depart`, and server 1 or 2 for `start` and `depart` and None otherwise. At t_stop, return the state: the arrival times of the waiting customers in queue order, and for each server None or {arr, elapsed, total}, where elapsed is the time since the customer started service, measured up to t_stop, and total is the service requirement of every customer in service. A customer that has not departed by t_stop is still in service, even if its departure time equals t_stop.

**Outputs over the window [t_start, t_stop).**

- `y1`: the mean of (departure time − arrival time) over the customers who depart in the window. The arrival time of a customer in the starting state is the arr value given for it. If no customer departs in the window, y1 is NaN.
- `y2`: the total time in the window during which Server 2 holds a customer, divided by (t_stop − t_start).
- `n_balk`: the number of balk events in the window.

### Input models

1. **Arrivals.** A nonhomogeneous Poisson process with a piecewise-constant rate: one rate λ_p (customers per minute) for each period p = 0, …, 15, constant within that period. Fit each λ_p by maximum likelihood from the recorded arrival times of period p over all days in the history file, balked arrivals included: λ_p = (number of arrivals in period p over all days) / (number of days × 30). To simulate, draw exponential inter-arrival times with rate λ_p, starting at t_start.

2. **Service requirements.** A lognormal distribution: the natural logarithm of a service requirement is normal with mean m and standard deviation s (both in units of ln(minutes)). The same distribution for both servers and in every period. Fit m and s by maximum likelihood from all recorded service requirements in the history file: m = the mean of ln(x), and s = the square root of the mean of (ln(x) − m)², over all recorded x. Draw each new service requirement as exp(m + s·Z), with Z a standard normal draw from rng.

3. **Total service of a customer already in service.** For a customer in service at t_start whose total is None, with elapsed time e, draw its total T from the lognormal distribution of item 2 conditional on T > e. Let F be the lognormal cumulative distribution function with parameters m and s. Draw U uniformly on (F(e), 1) from rng and set T = F⁻¹(U). The remaining service time is T − e. Do not use the unconditional distribution, and do not treat the remaining time as independent of e.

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
