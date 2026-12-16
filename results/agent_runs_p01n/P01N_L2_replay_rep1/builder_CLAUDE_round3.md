# Task: build a simulation model of a help desk

You are a simulation modeler. Build a discrete-event simulation model of the help desk described below, using the historical data in `data/`. Write the model in `sim/`.

## Rules

- Work **only inside this folder**: `C:\TwinAutoRuns\P01N_L2_replay_rep1\builder`. Do not open, list, search or run anything outside it, for any reason. This includes the parent folder and any sibling folders.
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

**Entities and resources.** Customers arrive at a help desk that has two servers, Server 1 and Server 2, and one waiting line. Each server serves one customer at a time. At any moment a customer is waiting in the line, being served by Server 1 or Server 2, or has left.

**Capacity.** At most 8 customers may be in the system at any time. The number in the system is the number of customers waiting plus the number being served.

**Queue discipline.** The waiting line is first come, first served: waiting customers start service in the order in which they joined the line.

**Time and simultaneous events.** Time is measured in minutes from the start of the period. Events are processed in time order. Events at the same instant are processed in this order: first all departures (Server 1's, then Server 2's), then all arrivals (in customer-id order). Immediately after each processed event, the start rules below are applied, Server 1's rule first and then Server 2's rule. Recorded events are listed in processing order. An arrival event is recorded before any start it causes, and a depart event is recorded before any start it causes.

**Arrivals and balking.** When a customer arrives at time t (after all departures at time t have been processed), let N be the number of customers in the system at that moment.
- If N = 8, the customer balks: a `balk` event is recorded for the customer, the customer leaves at once, does not join the line and does not return.
- If N < 8, the customer joins the end of the waiting line and an `arrive` event is recorded for the customer.

**Start rules.**
- Server 1 rule: whenever Server 1 is idle and at least one customer is waiting, the customer at the front of the line starts service at Server 1 at that moment. A `start` event is recorded with server 1. This rule is applied after every processed event.
- Server 2 rule: Server 2 starts a customer only if it is idle and at least 3 customers are waiting in the line at that moment, counting a customer who has just joined the line (customers being served are not counted). This check is made whenever Server 2 becomes free, whenever a customer joins the waiting line, and at the start of the simulated window (see below). When the condition holds, the customer at the front of the line starts service at Server 2 and a `start` event is recorded with server 2. Server 2 starts no customer at any other time. Once a customer has started service at Server 2, that service runs to completion.

**Service and departure.** A customer who starts service at time t with service requirement S (see Input models) departs at time t + S. At that moment a `depart` event is recorded with the customer id and the server number, and the server becomes idle. The start rules are then applied.

**Simulated window.** The simulator starts from the given state at time t_start. Before the first event at or after t_start is processed, the start rules are applied once; for a consistent state this changes nothing. Then every event with time t such that t_start ≤ t < t_stop is processed. Events at t_stop or later are not processed. A customer in service whose remaining service is zero at t_start departs at t_start, as a departure event at t_start.

**Interpretation of the input state.** A customer in service at t_start with arrival time a, elapsed service e and full requirement T started service at time t_start − e and departs at t_start − e + T. Its remaining service is T − e. If T is not given, the remaining service is drawn as described under Input models, and the departure time is t_start plus that remaining service. A waiting customer keeps its arrival time and its place in the line.

**Customer ids.** Arrivals that are simulated are numbered 0, 1, 2, … in order of arrival from t_start. For fixed arrivals the id of an arrival is its position in the given list of arrival times for the whole period; arrivals before t_start are skipped but still take their positions in the numbering. Customers in the input state keep the ids given in the input; if no ids are given, the waiting customers are numbered −1, −2, … from the front of the line and the customers in service at Server 1 and Server 2 are numbered −100 and −101.

**Outputs over [t_start, t_stop).**
- `y1`: the arithmetic mean of (departure time − arrival time) over the customers who depart in the window, where the arrival time of a customer already in the system at t_start is its arrival time from the input state. `y1` is NaN if no customer departs in the window.
- `y2`: the total length of time within the window during which Server 2 is serving a customer (from the start of the service, or from t_start if the service began earlier, until its departure or the end of the window), divided by (t_stop − t_start). `y2` is NaN if the window has zero length.
- `n_balk`: the number of `balk` events in the window.

**Returned state at t_stop.** After all events with time less than t_stop have been processed and the start rules applied: the arrival times of the waiting customers in queue order; for each server either no customer or the customer's arrival time, its elapsed service (t_stop minus the time its service started), and its full service requirement; and the customer ids of the waiting customers and of the customers in service.

### Input models

**Arrivals.** Arrivals form a Poisson process whose rate depends only on the period of the day. For period index p (0–15), the rate is λ_p arrivals per minute, constant over the 30 minutes of that period and the same on every day. Arrivals do not depend on the state of the system; a customer who balks is still an arrival. Simulated arrivals in the window are generated from t_start: the first arrival is at t_start plus an exponential inter-arrival time with rate λ_p, and each later arrival follows after another exponential inter-arrival time with rate λ_p, until t_stop. Fit one rate per period index: λ_p is the number of arrivals (balked customers included) in all history periods with index p, divided by 30 minutes times the number of history periods with index p (the maximum-likelihood rate of a Poisson process). Fitting produces 16 rates.

**Service requirements.** Service requirements follow a gamma distribution with shape k and scale θ (minutes), with density proportional to x^(k−1)·exp(−x/θ) for x > 0, so the mean is kθ. The same distribution applies to Server 1 and Server 2 and to every period. Service requirements are independent of arrivals, balking and of the server. Fit k and θ by maximum likelihood to all service values in the history `service` lists, with the location fixed at zero.

**Customers in service at t_start.** If the input gives the full requirement T, use it. If T is not given, the customer has not yet departed, so its full requirement is greater than its elapsed service e. Draw T from the gamma distribution restricted to values greater than e (for example by inverse-distribution sampling: draw a uniform number u between F(e) and 1, where F is the gamma distribution function, and take T as the value with F(T) = u; or by rejection sampling, drawing until the value exceeds e). The remaining service is T − e, and the customer departs at t_start + (T − e). The full requirement recorded at t_stop is T.

**Service requirements of customers who start in the window.** If the fixed service list is given, each customer who starts service at or after t_start takes the next value of the list, in start order across both servers. Customers already in service at t_start do not use the list. When the list is exhausted, or when no list is given, the requirement of each customer who starts service is drawn from the gamma distribution with the fitted shape and scale.

**Random numbers.** All random draws use the supplied random generator. Nothing is drawn for an input that is given as fixed.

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
