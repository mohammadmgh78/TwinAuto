# Task: build a simulation model of a help desk

You are a simulation modeler. Build a discrete-event simulation model of the help desk described below, using the historical data in `data/`. Write the model in `sim/`.

## Rules

- Work **only inside this folder**: `C:\TwinAutoRuns\P01N_L2_review_rep1\builder`. Do not open, list, search or run anything outside it, for any reason. This includes the parent folder and any sibling folders.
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
This section is the complete specification of the model. Implement exactly what it says, and use exactly the input families it names.

### Entities and capacity

- The help desk has two servers, Server 1 and Server 2, and one queue. Waiting customers form a single first-come-first-served queue.
- A customer is in the system from its arrival until its departure. The number in the system is the number of customers waiting in the queue plus the number in service.
- At most 8 customers can be in the system at any time.
- Each server serves at most one customer at a time.

### Arrivals and balking

- Customers arrive according to the input model *Arrivals* below. Every arrival, including one that balks, takes the next customer id (see *Arrival stream and ids*).
- At an arrival, if the number in the system is already 8, the customer **balks**: it leaves at once, the simulator records a `balk` event, and the balk is counted in `n_balk`. A balking customer never enters the queue and never returns.
- Otherwise the customer records an `arrive` event and joins the end of the queue. Then the dispatch step below is run.

### Server rules

- Service is non-preemptive: once a customer starts service, that server serves it to completion, whatever happens meanwhile.
- **Server 1** starts the customer at the front of the queue whenever Server 1 is free and the queue is not empty.
- **Server 2** is an overflow server. It starts the customer at the front of the queue only if the queue holds at least 3 customers at that moment, counting the front customer itself (that is, the number of customers in the queue, not counting customers in service, is 3 or more). This check is made at exactly two moments: (a) when Server 2 becomes free, that is, when its customer departs; (b) whenever a customer joins the queue. If the check fails, Server 2 stays idle until the next of those two moments. Once Server 2 has started a customer, it serves that customer to completion regardless of the queue.
- **Dispatch step.** Run after every departure and after every arrival that joins the queue, in this order: (1) if Server 1 is free and the queue is not empty, Server 1 starts the front customer; (2) if Server 2 is free and the queue holds at least 3 customers, Server 2 starts the front customer. In a consistent state step (1) never leaves Server 1 free with a non-empty queue, so the two steps never compete for the same customer.

### Order of processing

- The simulator repeatedly processes the earliest pending event among: the next arrival, the departure of the customer in Server 1, and the departure of the customer in Server 2.
- Events at the same time are processed in this order: departures first (Server 1 before Server 2), then arrivals in id order. A customer arriving at the same time as a departure therefore sees the departed customer already gone.
- Each processed event is followed by the dispatch step.
- Before the first event at or after `t_start`, run the dispatch step once on the given state. In a consistent state this changes nothing.
- A **departure** of customer `c` from server `s` at time `t` records a `depart` event `(t, c, s)`, frees server `s`, and then runs the dispatch step. The customer's time in system is `t` minus its arrival time.
- A **start** of customer `c` on server `s` at time `t` (made only in the dispatch step) records a `start` event `(t, c, s)`. The customer's service requirement is fixed at that moment (see *Service requirements*), and the customer departs at `t` plus that requirement.

### The state at `t_start`

- The given state is taken as it is. No event is recorded for it.
- Waiting customers keep their arrival times and ids, in queue order. Their arrival times are relative to the period start and may be negative, because a customer can have arrived in an earlier period.
- A customer in service keeps its arrival time and id. Its total service requirement `T` is `total` if `total` is given. If `total` is `None`, draw `T` as stated under *Residual service* in *Input models*. Its departure is at `t_start + (T − elapsed)`. A remaining service below 0 is treated as 0. A customer with remaining service 0 departs at `t_start`, as a departure event processed at `t_start`.

### Arrival stream and ids

- If `fixed['arrivals']` is given, use exactly those times. Arrival times before `t_start` are skipped, because those customers are already in the given state. The customer id of an arrival is its position in the list, counting from 0 and including skipped entries. Arrivals at or after `t_stop` are not processed.
- If `fixed['arrivals']` is `None`, generate the arrivals from `t_start` as stated under *Arrivals*. Simulated arrivals are numbered 0, 1, 2, … in order of arrival time. Arrivals at or after `t_stop` are not processed.

### Service requirements

- The service requirement of a customer is fixed when it starts service.
- If `fixed['service']` is given, the requirements are taken in order from that list, one per customer that starts service in the window, in start order across both servers. When the list runs out, each further requirement is drawn as stated under *Service requirements* in *Input models*.
- If `fixed['service']` is `None`, every requirement is drawn as stated under *Service requirements*.

### Outputs over the window `[t_start, t_stop)`

- `y1`: the mean of (departure time minus arrival time) over the customers whose `depart` event falls in the window. Customers already in the given state count with their recorded arrival times. `y1` is NaN if no customer departs in the window.
- `y2`: the total time in the window during which Server 2 is serving a customer (from the customer's start of service, or from `t_start` if it is already in service, until its departure, clipped to the window), divided by `t_stop − t_start`.
- `n_balk`: the number of `balk` events in the window.
- If `t_stop` equals `t_start`, no event is processed, `y1` is NaN, `y2` is 0.0 and `n_balk` is 0.

### Recorded events and end state (when `record=True`)

- `events`: every event processed in the window, in processing order, each as `(time, event, customer, server)`. Times are relative to the period start. `server` is 1 or 2 for `start` and `depart`, and `None` for `arrive` and `balk`.
- `state` at `t_stop`: `queue` lists the arrival times of the waiting customers in queue order. For each server, `None` if idle, otherwise `{'arr', 'elapsed', 'total'}`: `arr` is the arrival time, `elapsed` is the service received up to `t_stop` (for a customer in service at `t_start`, this is its given elapsed plus `t_stop − t_start`), and `total` is its service requirement. For a customer in the given state with `total` given, `total` is that value. For a customer in the given state with `total` `None`, `total` is the `T` drawn at `t_start`. `ids` gives the customer ids of the waiting customers and of the customers in each server.

### Input models

#### Arrivals

- The arrival process is a **non-homogeneous Poisson process whose rate is piecewise constant over the 16 periods**. Within period `p` (0–15), arrivals form a homogeneous Poisson process with rate `lam[p]` in customers per minute. Arrivals are independent of the system state, of service and of balking. Balking customers are part of this process.
- Fit one rate per period by maximum likelihood: `lam[p]` = (the number of arrival times in period `p` over all days in `data_dir`) divided by (the number of days in `data_dir` times 30). The rate is the same on every day; do not add any day-to-day random variation.
- When arrivals are simulated, generate, for the current period, a homogeneous Poisson process with rate `lam[period]` from `t_start` to the end of the period (minute 30), using `rng`.

#### Service requirements

- Every service requirement is drawn from a **lognormal distribution**, independently of the other requirements, of the arrivals and of the balking. Its parameters are `mu_log` and `sigma`: the requirement `S` satisfies `log(S) ~ Normal(mu_log, sigma)`. Server 1 and Server 2 use the same distribution. The distribution does not vary with the period or the day: use one set of parameters for the whole day.
- Fit by maximum likelihood over all service requirements in all records in `data_dir`, with `n` the number of requirements: `mu_log` = the mean of `log(S)`, and `sigma` = the standard deviation of `log(S)` with divisor `n` (not `n − 1`).

#### Residual service of a customer already in service

- If the customer's `total` is `None`, its elapsed service is `elapsed` (given). Let `F` be the cumulative distribution function of the lognormal distribution above. Draw `U` uniformly from (0, 1) using `rng`, and set `T = F⁻¹(F(elapsed) + U × (1 − F(elapsed)))`. Then `T` is the total service requirement of the customer, drawn from the lognormal distribution conditioned on `T > elapsed`. The customer departs at `t_start + (T − elapsed)`. If `F(elapsed)` is 0 (`elapsed` is 0), this is an ordinary unconditioned lognormal draw.

#### What `fit()` returns

- A dictionary with `lam` (a list of 16 arrival rates, indexed by period), `mu_log` and `sigma`. All are estimated from the data in the folder passed to `fit()`.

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
