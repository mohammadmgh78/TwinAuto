# Task: build a simulation model of a help desk

You are a simulation modeler. Build a discrete-event simulation model of the help desk described below, using the historical data in `data/`. Write the model in `sim/`.

## Rules

- Work **only inside this folder**: `C:\TwinAutoRuns\P01N_L3_replay_rep2\builder`. Do not open, list, search or run anything outside it, for any reason. This includes the parent folder and any sibling folders.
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

The help desk has two servers, Server 1 and Server 2, and one first-come-first-served (FCFS) waiting queue. Times are in minutes from the start of the 30-minute period being simulated. The simulator processes discrete events in time order using the rules below.

### Customers, capacity and counts

- A customer is either waiting in the queue, in service at Server 1, or in service at Server 2.
- The number in system is the number of waiting customers plus the number in service. It is between 0 and 8.
- At most 8 customers can be in the system at any time.
- Customers are numbered by the simulator as described under *Recording*.

### Order of processing

- Events are processed one at a time, in time order.
- Events at the same instant are processed in this order: (1) completion of service at Server 1, (2) completion of service at Server 2, (3) arrivals, one at a time, in arrival order.
- After each processed event, apply the start checks in this order: first the Server 1 check, then the Server 2 check. Each check starts at most one customer.
- The state at `t_start` is used exactly as given. No start check is applied before the first event at or after `t_start`.
- Events at times `t_stop` or later are not processed.

### Arrivals and balking

- Every arrival, whether admitted or balked, receives the next customer id.
- If the number in system is 8 when a customer arrives, the customer balks. Record a `balk` event for the customer. The customer leaves at once, does not join the queue, and never returns. Count the balk in `n_balk`.
- If the number in system is less than 8 when a customer arrives, the customer joins the end of the queue. Record an `arrive` event. Then apply the start checks (see below).

### Server start rules

- **Server 1 check.** If Server 1 is idle and the queue is not empty, Server 1 takes the customer at the front of the queue and starts that customer's service at the current time. This check is made when Server 1 becomes free and whenever a customer joins the queue.
- **Server 2 check.** Server 2 is an overflow server. If Server 2 is idle and at least 3 customers are waiting in the queue at that moment (customers in service are not counted, and the customer who has just joined is counted), Server 2 takes the customer at the front of the queue and starts that customer's service at the current time. Otherwise Server 2 stays idle, even if customers are waiting. This check is made when Server 2 becomes free and whenever a customer joins the queue.
- Once a customer has started service at a server, the service is non-preemptive: it runs to completion at that server.
- When a customer starts service, that customer leaves the queue; the remaining waiting customers keep their order.
- The queue is FCFS. There is no priority and no reneging: a waiting customer never leaves the queue except by starting service.

### Service and completions

- When a customer starts service, the service requirement is drawn from the service distribution given under *Input models*, unless the simulator is given a fixed value for that customer. The customer's service completes at the start time plus the requirement. At completion, record a `depart` event for that server, the server becomes idle, the customer leaves the system, and the start checks apply.
- A customer in service at `t_start` is described by its arrival time, the service already received (`elapsed`), and its full requirement (`total`).
  - If `total` is given, the customer completes at `t_start + (total − elapsed)`.
  - If `total` is `None`, the full requirement is drawn from the service distribution **conditioned on being greater than `elapsed`** (a customer still in service has not yet finished). Concretely, with `F` the service distribution's cumulative distribution function, draw `U` uniformly from the interval `(F(elapsed), 1)` and set the full requirement to `F⁻¹(U)`. The customer completes at `t_start` plus (full requirement − `elapsed`), and `total` is that full requirement.
- A customer whose remaining service is 0 completes at `t_start`.

### Recording

- Customer ids: arrivals in the window are numbered in order of arrival, starting from 0 and including balked customers. Customers already in the system at `t_start` keep the ids given in `ids` (or the defaults: −1, −2, … for the queue, front first; −100 for Server 1's customer; −101 for Server 2's customer).
- Events recorded (when `record=True`) are every event processed, in processing order, as tuples `(time, event, customer, server)`, with times relative to the period start:
  - an admitted arrival records `arrive` and, if it starts service at once, `start` immediately after it;
  - a balked arrival records `balk` only;
  - a start records `start` with the server number;
  - a completion records `depart` with the server number.
- The state at `t_stop` records the queue (arrival times, front first), each server's customer (arrival time, `elapsed` measured up to `t_stop`, and `total` filled in), and the ids, in the same format as the input state.

### Outputs

- `y1`: the mean of (departure time − arrival time) over the customers who depart in the window `[t_start, t_stop)`. For customers already in the system at `t_start`, the arrival time is the time given in the state (it may be negative, since it is measured from the period start). If no customer departs in the window, `y1` is NaN.
- `y2`: the total length of time in `[t_start, t_stop)` during which Server 2 is serving a customer, divided by `t_stop − t_start`. Service in progress at `t_start` counts from `t_start`.
- `n_balk`: the number of balk events in `[t_start, t_stop)`.

### Input models

**Arrivals.** The arrival process is a nonhomogeneous Poisson process whose rate is constant within each of the 16 half-hour periods of the day. Let `λ_p` (customers per minute) be the rate in period `p`, `p` = 0 to 15. Within period `p`, arrivals form a homogeneous Poisson process of rate `λ_p`, so inter-arrival times are exponential with mean `1/λ_p`. Balking does not change the arrival process, and balked customers are counted as arrivals.
- Fit: one rate per period, estimated from the recorded arrivals of that period over all days in the data folder (the maximum-likelihood estimate of a Poisson rate: the number of arrivals in period `p` over all days divided by the total number of minutes of period `p` observed).
- Simulation: when the arrivals are not fixed, generate arrivals in `[t_start, t_stop)` with rate `λ_p` for the current period `p`, starting from `t_start`, with exponential inter-arrival times.

**Service.** Service requirements follow one lognormal distribution: `T = exp(M + S·Z)`, where `Z` is a standard normal variable, `M` is the mean of `ln T`, and `S` (> 0) is the standard deviation of `ln T`. The distribution is the same for Server 1 and Server 2 and is the same in every period of the day. Each service requirement is drawn independently.
- Fit: `M` and `S` estimated by maximum likelihood from all recorded service requirements in the data folder (over all periods and days): `M` is the mean and `S` the population standard deviation (divisor n) of the natural logarithms of the requirements.
- Simulation: a customer already in service at `t_start` with `total` = `None` gets its full requirement drawn from the lognormal distribution conditioned on exceeding `elapsed`, as described under *Service and completions*.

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
