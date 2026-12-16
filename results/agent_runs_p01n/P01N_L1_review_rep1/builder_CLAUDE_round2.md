# Task: build a simulation model of a help desk

You are a simulation modeler. Build a discrete-event simulation model of the help desk described below, using the historical data in `data/`. Write the model in `sim/`.

## Rules

- Work **only inside this folder**: `C:\TwinAutoRuns\P01N_L1_review_rep1\builder`. Do not open, list, search or run anything outside it, for any reason. This includes the parent folder and any sibling folders.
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

**Logic**

Entities and capacity. The help desk has two servers, Server 1 and Server 2, and one waiting queue in first-come-first-served order. At most 8 customers can be in the system at any time: those waiting in the queue plus those in service on either server. Time is in minutes from the start of the period. A period is 30 minutes long.

Arrivals and balking. Customers arrive at the times produced by the arrival process (see Input models). When a customer arrives and the system already holds 8 customers, the customer balks: record a `balk` event, the customer does not enter the queue and never returns, and n_balk increases by 1. Otherwise record an `arrive` event and the customer joins the back of the queue.

Service. Service is non-preemptive. A started customer is served for its service requirement (see Input models) and then departs. Both servers use the same service-time distribution. A departure is recorded as a `depart` event with the server number. A customer's time in system is its departure time minus its arrival time.

Start rules.
- Server 1 starts the customer at the front of the queue whenever Server 1 is idle and at least one customer is waiting. This rule is checked when Server 1 becomes free and whenever a customer joins the queue.
- Server 2 is an overflow server. It starts the customer at the front of the queue only if at least 3 customers are waiting at the moment of the check. This rule is checked when Server 2 becomes free and whenever a customer joins the queue. A balking customer does not join the queue and triggers no check. Once started, a service on Server 2 runs to completion.
- A start is recorded as a `start` event with the server number, at the start time. Its departure occurs at start time plus the service requirement.

Order of processing at the same instant. Process the events at one instant t in this order:
1. Departures at t: Server 1's departure first, then Server 2's.
2. Arrivals at t, one at a time in customer-id order. Each arrival balks if the system then holds 8 customers (queue plus customers in service). A non-balking arrival joins the back of the queue.
3. Start checks, in this order: first Server 1 (if idle and the queue is not empty, start the front customer); then Server 2 (if idle and at least 3 customers are waiting, start the front customer). Each server starts at most one customer per instant. The count of waiting customers for Server 2 is taken after Server 1's start.

Processing window. Process every event at a time t with t_start ≤ t < t_stop, in increasing time, handling the instants in the order above. Events at t_stop or later are not processed. Services in progress at t_stop simply remain in service.

Initial state. At t_start, before any event at t_start is processed, the system is the given state. Waiting customers keep their given arrival times and queue order. A customer in service on server s with elapsed service e and total T:
- If T is given, its departure time is t_start + (T − e).
- If T is None, draw its total service requirement T from the service distribution conditioned on exceeding e (see Input models), and its departure time is t_start + (T − e). Keep this T for the rest of the simulation and for the output state.
- If T − e is not positive, the customer departs at t_start (the departure is processed in step 1 at t_start). Treat a negative remainder as zero.

Customer ids. Use the ids given in the state input if present. Otherwise use −1, −2, … for the waiting customers (front first), −100 for the customer in Server 1 and −101 for the customer in Server 2. Customers arriving in the window are numbered 0, 1, 2, … in order of arrival. With fixed arrivals, the number is the position in the list. The numbering counts all arrivals, including balking customers.

Arrivals input. If fixed arrivals are given, use exactly those times (minutes from the period start). Arrivals before t_start are already represented in the state and are skipped. Arrivals at or after t_stop are not processed. If arrivals are not fixed, simulate them as described under Input models, starting from t_start.

Service input. If fixed service values are given, use them in order as the service requirements of the customers who start service at or after t_start, from the queue or from the initial state with no given total. When the list runs out, draw further requirements from the service distribution. Customers in the initial state whose total is given use that total. Customers in the initial state whose total is None use the conditional draw above, not the list.

Outputs over [t_start, t_stop):
- y1: the mean time in system (departure time minus arrival time) of the customers whose depart event falls in the window. Use NaN if there are none.
- y2: the total time within the window during which Server 2 is serving, divided by (t_stop − t_start). A service in progress at t_start counts from t_start.
- n_balk: the number of balk events in the window.

Recording. With record=True, return every event processed (`arrive`, `balk`, `start`, `depart`) in processing order, with its time relative to the period start, customer id and server number. A customer already in service at t_start has no `start` event in the window. Return the state at t_stop: the waiting customers' arrival times in queue order, each server's customer with its arrival time, its elapsed service up to t_stop, and its total (filled in for every customer in service), plus the ids.

### Input models

Use the random generator rng for all randomness.

1. Arrivals: a nonhomogeneous Poisson process that is piecewise constant over the day's 16 half-hour periods. In period p (p = 0 to 15), arrivals form a homogeneous Poisson process with rate λ_p per minute. The rate does not depend on the day, the system state or the number of customers. Family: Poisson process with one rate per period. Fitting: λ_p = (the total number of arrival times in period p over all days in the data, including balking customers) / (the number of distinct days in the data × 30 minutes). When simulating a part of a period, use λ_p: the first arrival after t_start is at t_start + an exponential draw with mean 1/λ_p, and subsequent gaps are exponential with the same mean, until t_stop. If λ_p is zero, there are no arrivals in that period.

2. Service requirements (in minutes, for both servers, for every period): lognormal, i.e. the requirement is exp(μ + σZ) with Z standard normal. One distribution for all periods and both servers. Fitting: μ and σ by maximum likelihood, that is the mean and the (population) standard deviation of the logarithms of all values in the `service` lists of all periods and all days in the data.

3. Remaining service of a customer in service at t_start whose total is None: with F the lognormal cumulative distribution function (fitted parameters), draw U uniformly on (0, 1) and set the total T = F⁻¹(F(e) + U·(1 − F(e))), where e is its elapsed service. If F(e) is numerically 1, the remaining time is 0. The remaining service is T − e.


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
