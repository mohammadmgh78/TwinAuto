# Task: build a simulation model of a help desk

You are a simulation modeler. Build a discrete-event simulation model of the help desk described below, using the historical data in `data/`. Write the model in `sim/`.

## Rules

- Work **only inside this folder**: `C:\TwinAutoRuns\P01S_L1_review_rep1\builder`. Do not open, list, search or run anything outside it, for any reason. This includes the parent folder and any sibling folders.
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
The help desk has two servers, Server 1 and Server 2, and one queue. The queue is first come, first served. Times are in minutes from the start of the simulated period.

### Capacity and service

- At most **8 customers** are in the system at any time. The number in the system is the number of customers waiting in the queue plus the number being served.
- Service is non-preemptive. A customer who starts service is served until completion, then departs and frees the server.

### Arrivals and balking

- Every arrival, including one that balks, receives the next customer id in order of arrival time.
- At an arrival, if 8 customers are in the system, the customer **balks**: record a `balk` event (no `arrive` event). The customer leaves at once, never returns, is not queued, and is counted in `n_balk`.
- Otherwise record an `arrive` event and the customer joins the end of the queue.

### Server rules

- **Server 1** starts the customer at the head of the queue whenever Server 1 is idle and the queue is not empty.
- **Server 2** is an overflow server. It starts the customer at the head of the queue only if, at the moment of the check, **at least 5 customers are waiting** in the queue. Customers being served are not counted as waiting. A waiting count taken at a join includes the arriving customer.
- Server 2 is checked only at these moments:
  1. when it becomes free (a service completion at Server 2);
  2. when a customer joins the queue while Server 2 is idle;
  3. at the start of the simulated part (`t_start`), if Server 2 is idle.
- If a check fails, Server 2 stays idle until the next check. Once Server 2 has started a customer, it serves that customer to completion, whatever the queue length becomes.

### Order of processing at one instant

Process the event times in increasing order. At each time `t`, do the following steps in this order.

1. **Departures.** Every service that completes at `t` is recorded as a `depart` event, and its server becomes free. If both servers complete at `t`, process Server 1 first.
2. **Starts.** If Server 1 is idle and the queue is not empty, Server 1 starts the head of the queue. Then, if Server 2 is idle and is being checked at `t` (by rule 1 or rule 3), apply the Server 2 check.
3. **Arrivals.** Process each arrival at `t` in turn. It is recorded as `balk` or `arrive` (see *Arrivals and balking*). If it joins the queue, apply step 2 again: Server 1 starts if idle, then the Server 2 check if Server 2 is idle (rule 2).

A customer who starts service at `t` gets a `start` event with its server number. Its departure time is `t` plus its service requirement.

### Simulated window and state

- Process every instant `t` with `t_start ≤ t < t_stop`. Nothing at or after `t_stop` is processed.
- At `t_start`, the customers in the input state are present. Each customer in service has a service end time of `t_start + (total − elapsed)`, where `total` is the given value or, if not given, the value drawn as described under *Input models*. A customer with `total − elapsed = 0` departs at `t_start`, in step 1.
- The `ids` in the input state are used as given. If they are not given, use the `events.csv` convention: −1, −2, … for the queue, front first; −100 for Server 1's customer; −101 for Server 2's customer.
- Customers already in service at `t_start` do not consume entries from `fixed.service`. Only customers who start service at or after `t_start` do.

### Outputs

- `y1`: mean of (departure time − arrival time), over customers who depart at a time `t` with `t_start ≤ t < t_stop`. Use the arrival time from the input state for customers already in the system. `NaN` if no customer departs in the window.
- `y2`: (total time in `[t_start, t_stop)` during which Server 2 is serving a customer) ÷ `(t_stop − t_start)`. A service on Server 2 counts from its `start` time until its `depart` time, clipped to the window.
- `n_balk`: number of `balk` events with `t_start ≤ t < t_stop`.
- State at `t_stop`: the queue in order, with arrival times and ids. For each server, the customer's arrival time, its service received up to `t_stop` (`elapsed`), its full requirement (`total`) and its id. A customer in service at `t_start` has `elapsed` = given `elapsed` + (`t_stop − t_start`).

### Input models

1. **Arrivals.** Within each period `p` (0 to 15), arrivals form a homogeneous Poisson process with rate `λ_p` per minute, independent of the system state and of service times. The family is Poisson with one rate per period. Fit each `λ_p` by maximum likelihood on the data: `λ_p` = (number of arrivals in period `p` over all days in the data, including balkers) ÷ (30 × number of distinct days in the data). When `fixed.arrivals` is `None`, generate the arrivals of period `period` from `t_start` onward at rate `λ_period`, using exponential inter-arrival times, and number them from 0. Stop generating when the time reaches 30 minutes.

2. **Service requirements.** Each requirement `S` is lognormal: `S = exp(μ + σZ)`, with `Z` standard normal. Fit `μ` and `σ` once, for all periods and both servers, as the sample mean and the population standard deviation (ddof = 0) of `ln(S)` over every service value in the data. A requirement is drawn when a customer starts service, when `fixed.service` is `None` or has run out, independently of everything else.

3. **Remaining service of a customer in service at `t_start` with `total` not given.** Let `e` be the given `elapsed`, and `F` the lognormal CDF with the fitted `μ` and `σ`. Draw `u` uniformly on `(F(e), 1)`, set `total = F⁻¹(u)`, and use `remaining = total − e`. Do this only for customers whose `total` is `None` in the input state.

4. **Random numbers.** Use the `rng` argument for all draws.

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
