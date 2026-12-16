# Task: build a simulation model of a help desk

You are a simulation modeler. Build a discrete-event simulation model of the help desk described below, using the historical data in `data/`. Write the model in `sim/`.

## Rules

- Work **only inside this folder**: `C:\TwinAutoRuns\P01C_replay_rep3\builder`. Do not open, list, search or run anything outside it, for any reason. This includes the parent folder and any sibling folders.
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

A help desk with two servers (Server 1 and Server 2) and one shared first-come-first-served (FCFS) queue. Time is in minutes. A day has 16 half-hour periods (0–15) and starts empty.

### Entities and capacity

- Customers arrive one at a time. Each customer needs one service, from either server.
- Capacity: at most **8 customers in the system** (customers waiting in the queue plus customers in service).
- **Balking:** a customer who arrives when 8 customers are in the system (counted after processing every departure at the same instant, see *Order of processing*) balks: they leave at once, are never served and do not return. A balking customer is recorded as a `balk` event (no `arrive` event). Otherwise the customer is admitted and is recorded as an `arrive` event.

### Queue discipline

- One queue, FCFS: whichever server starts a customer always takes the customer at the **front** of the queue (the one who arrived earliest among those waiting).
- Service is non-preemptive: once a server starts a customer, it serves that customer until the service requirement is complete. Nobody leaves the queue once admitted.

### Server 1

- Server 1 starts serving the front customer **whenever it is idle and the queue is not empty**. This is checked after every event (arrival, departure from either server).

### Server 2 (overflow server)

- Server 2 starts serving the front customer **only if it is idle and at least 3 customers are waiting in the queue at that moment** (the queue count excludes customers in service; when the check is triggered by a customer joining, that customer is counted).
- This rule is checked at exactly two kinds of moment:
  1. when Server 2 becomes free (a departure from Server 2), and
  2. whenever an admitted customer joins the queue.
- It is not checked at other moments (for example, not when Server 1 has a departure). When Server 2 starts, it takes one customer only; after that, the rule is checked again only at the next moment of kind 1 or 2.

### Order of processing at the same instant

When several events occur at the same time, process them in this order:
1. All departures at that instant (Server 1 before Server 2). After each departure: if it was from Server 1, apply Server 1's start rule; if it was from Server 2, apply Server 1's start rule and then Server 2's start rule.
2. Then arrivals at that instant, one by one in arrival order. For each arrival: apply the balking rule. If admitted, the customer joins the back of the queue; then apply Server 1's start rule (Server 1 takes the front customer if idle); then apply Server 2's start rule, counting the customers still waiting after Server 1's possible start.

A customer who starts service at time t whose service requirement is 0 departs at t. Server 1 always has priority over Server 2 when both could take the same customer: Server 1's rule is applied first.

### Outputs per period (or per simulated window)

- `y1`: mean time in system (departure time minus arrival time, in minutes) of the customers who **depart** during the period/window, including customers who arrived in an earlier period; NaN if nobody departs.
- `y2`: fraction of the period/window during which Server 2 is busy serving a customer.
- `n_balk`: number of customers who balked during the period/window.

### Input models

1. **Arrivals:** a non-homogeneous Poisson process with a **piecewise-constant rate: one rate per half-hour period of the day (16 rates)**, the same for every day. Within a period, arrivals are a homogeneous Poisson process (exponential interarrival times with that period's rate; equivalently, a Poisson number of arrivals placed uniformly over the period). Fit each period's rate as the number of arrivals recorded in that period (including balked customers) over all days, divided by the total recorded time of that period (number of days × 30 minutes). When simulating a window that starts at `t_start` inside a period, simulate arrivals from `t_start` with that period's rate (memoryless; no carry-over from earlier arrivals).
2. **Service requirements:** independent and identically distributed **lognormal** (two parameters, no shift/location parameter), the **same distribution for both servers and for all periods and days**, independent of the arrival process and of the system state. Fit by maximum likelihood to all recorded service requirements (the `service` lists of all periods).
3. **Remaining service of a customer already in service** (state given with `total = None` and elapsed service `e`): draw the full requirement S from the fitted lognormal **conditional on S > e** (for example by inverse-CDF sampling on the truncated distribution), and the remaining time is S − e.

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
