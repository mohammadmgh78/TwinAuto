# Task: build a simulation model of a help desk

You are a simulation modeler. Build a discrete-event simulation model of the help desk described below, using the historical data in `data/`. Write the model in `sim/`.

## Rules

- Work **only inside this folder**: `C:\TwinAutoRuns\P01C_output_rep3\builder`. Do not open, list, search or run anything outside it, for any reason. This includes the parent folder and any sibling folders.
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

- Customers arrive at a help desk with two servers, Server 1 and Server 2, and one shared waiting line (the queue).
- Each customer needs one service. The service requirement (minutes) is the same for either server. Service is non-preemptive: once a server starts a customer, it serves that customer to completion and then becomes free.
- Each day has 16 half-hour periods (0–15). The system is empty at the start of each day (period 0 of every day starts with an empty queue and both servers idle). From one period to the next within a day the state carries over unchanged.

### Capacity and balking

- At most 8 customers can be in the system: the waiting customers plus the customers in service (0, 1 or 2).
- When a customer arrives, count the number in system N just before that customer (after all departures and service starts at earlier times or earlier in the same instant have been processed; see the processing order below).
  - If N ≥ 8, the customer balks: it leaves immediately, never joins the queue, never returns, and is counted in `n_balk`. Record a `balk` event and no `arrive` event.
  - If N < 8, the customer is admitted: record an `arrive` event and put the customer at the back of the queue. Then apply the dispatch rule.

### Queue discipline

- One single first-come-first-served queue. Whichever server starts a customer always takes the customer at the front of the queue (earliest arrival among those waiting).

### Server start rules (dispatch rule)

Apply the dispatch rule right after every admitted arrival and right after every departure:

1. **Server 1:** if Server 1 is idle and the queue is not empty, Server 1 starts serving the customer at the front of the queue. Server 1 never stays idle while someone is waiting.
2. **Server 2 (overflow):** then, if Server 2 is idle and the number of customers waiting in the queue is **at least 3** (counting the customer who has just joined, and after any start by Server 1 in step 1), Server 2 starts serving the customer at the front of the queue. If fewer than 3 are waiting, Server 2 stays idle, even when customers are waiting.

Server 2's rule is therefore checked when Server 2 becomes free and whenever a customer joins the queue. Customers in service do not count as waiting.

A service start happens at the same instant as the event that triggered it. The customer's service requirement is assigned when service starts.

### Processing order at the same instant

When several events fall at the same time:
1. departures first (Server 1's before Server 2's), each followed by the dispatch rule;
2. then arrivals, in arrival order, each one's admission or balk decision followed by the dispatch rule.

A customer in service whose remaining service time is 0 at `t_start` departs at `t_start`, before anything else.

### Outputs (per period, or per window [t_start, t_stop))

- `y1`: the mean time in system (departure time minus arrival time, in minutes) of the customers who depart in the window. This includes customers who arrived in an earlier period, whose arrival times relative to the period start are negative. Balked customers are not included. NaN if no one departs.
- `y2`: the fraction of the window during which Server 2 is busy serving a customer.
- `n_balk`: the number of arrivals in the window that balked.

### Input models

- **Arrivals:** a non-homogeneous Poisson process with a piecewise-constant rate: one rate per half-hour period of the day (16 rates, λ_0 … λ_15), with the same rates on every day. Within a period, interarrival times are exponential with that period's rate (equivalently: a Poisson number of arrivals, placed uniformly at random over the period). Fit each λ_p as the total number of recorded arrivals in period p over all days (including customers who balked) divided by the total observed time of that period (number of days × 30 minutes). When simulating from `t_start` within a period, generate arrivals on [t_start, t_stop) at that period's rate.
- **Service requirements:** independent and identically distributed **lognormal** (two parameters, no shift: log of the service time is normal with mean μ and standard deviation σ). The distribution is the same for both servers and for all periods and days, and independent of the arrivals and the system state. Fit μ and σ by maximum likelihood (mean and standard deviation of the log service times) on all recorded service requirements (the `service` lists of all periods).
- **Customers already in service with unknown total:** when a server's customer has elapsed service e and no recorded total, draw the remaining service from the lognormal conditional on the total exceeding e. Draw U uniform on (F(e), 1), where F is the fitted lognormal CDF. Set total = F⁻¹(U) and remaining = total − e.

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
