# Task: build a simulation model of a help desk

You are a simulation modeler. Build a discrete-event simulation model of the help desk described below, using the historical data in `data/`. Write the model in `sim/`.

## Rules

- Work **only inside this folder**: `C:\TwinAutoRuns\P01S_L2_review_rep2\builder`. Do not open, list, search or run anything outside it, for any reason. This includes the parent folder and any sibling folders.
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
The help desk has two servers, Server 1 and Server 2, and one queue shared by both. Times are in minutes measured from the start of the simulated period.

### Customers, capacity and the day

- A customer is either waiting in the queue, in service at Server 1, in service at Server 2, or has left (departed or balked).
- At most 8 customers can be in the system at once: the number waiting in the queue plus the number in service at Server 1 and Server 2.
- A simulated day consists of 16 consecutive periods of 30 minutes, simulated in order from period 0 to period 15. Each day starts with an empty system: empty queue, both servers idle. Nothing is carried from one day to the next.

### Arrivals and balking

- Customers arrive at the times given by the arrival process (see Input models). Arrivals do not depend on the state of the system.
- If 8 customers are in the system at the instant of an arrival, the arriving customer balks: it leaves at once, does not join the queue, never returns, and is counted in n_balk.
- Otherwise the arriving customer joins the back of the queue and keeps its arrival time. The server rules below are then applied.

### Queue order

- The queue is ordered by joining, and customers are taken from it first-in-first-out. Its front is the customer who has waited longest; its back is the customer who joined most recently. Both servers take the customer at the front.

### Server rules

- Server 1 is first-in-first-out. Whenever Server 1 is idle and the queue is not empty, it immediately takes the customer at the front of the queue and starts that customer's service.
- Server 2 is an overflow server. It starts a customer only if at that moment at least 3 customers are waiting in the queue. When it starts, it takes the customer at the front of the queue (the one who has waited longest, the same customer Server 1 would take next) and begins that customer's service immediately. The waiting count used for this test includes a customer who has just joined, and is taken after Server 1 has taken its customer at that instant.
- The Server 2 test is made at exactly two moments: (a) when Server 2 becomes free, that is, when its service ends; (b) when a customer joins the queue. It is not made at any other time, including when Server 1 takes a customer from the queue. If the test fails, Server 2 stays idle until the next time the test is made.
- Service is non-preemptive at both servers: once a customer's service has started at a server, it runs to completion at that server, and the customer departs at its end.

### Order of processing at the same instant

- Events are processed in time order. Events at the same instant are processed in this order: first service completions (departures), Server 1 before Server 2; then arrivals, in order of arrival.
- After each departure or arrival, the Server 1 rule is applied first, and then the Server 2 test if it is due at that event (case (a) or (b) above).
- At t_start the given state is taken as it is; the server rules are applied only after events.

### Service

- The service requirement of a customer is the time its service takes. It is drawn when the customer's service starts, unless it is given as an input (see Input models). Both servers use the same distribution.
- A service that starts at time s with requirement r ends, and the customer departs, at time s + r.

### Outputs over the window [t_start, t_stop)

- y1: mean time in system, departure time minus arrival time, over the customers who depart in the window. A customer in the system at t_start keeps its original arrival time. NaN if no customer departs in the window.
- y2: the fraction of the window during which Server 2 is serving a customer, that is, the total time in the window from each Server 2 service start until its departure, divided by (t_stop − t_start).
- n_balk: the number of customers who balk in the window.

### Input models

Two stochastic components are simulated; nothing else is random.

1. **Arrival process.** Family: Poisson process (exponential interarrival times) with a rate that is piecewise constant over the day. Parameters: one rate for each of the 16 periods of the day (period p is the 30-minute interval from 30p to 30p+30 minutes), the same on every day. Fit each rate from the arrivals of that period over all days. The arrival process includes the customers who will balk. When arrivals are simulated, they are drawn from t_start onward, using the rate of the current period; the time to the next arrival is exponential with that rate.
2. **Service requirements.** Family: lognormal (the logarithm of the requirement is normal). Parameters: the mean and standard deviation of the logarithm of the requirement, fitted from all recorded service requirements, the same for every period, every day and both servers. Each service that starts draws an independent requirement from this distribution.
3. **Customer in service at t_start with no given total.** Its requirement T has the lognormal distribution of component 2, conditioned on the customer still being in service at t_start, that is T > e, where e is the service already received. Draw it by inversion: with F the fitted lognormal distribution function, draw U uniformly on (F(e), 1), set T = F⁻¹(U), and set the remaining service to T − e. The customer departs at t_start + (T − e); a remaining service of 0 means it departs at t_start.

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
