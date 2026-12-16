# Task: build a simulation model of a help desk

You are a simulation modeler. Build a discrete-event simulation model of the help desk described below, using the historical data in `data/`. Write the model in `sim/`.

## Rules

- Work **only inside this folder**: `C:\TwinAutoRuns\P01S_L1_review_rep3\builder`. Do not open, list, search or run anything outside it, for any reason. This includes the parent folder and any sibling folders.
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

**Entities and capacity.** The help desk has two servers, Server 1 and Server 2, and one first-come-first-served queue. A customer is *in the system* from arrival until departure. At most **8 customers** may be in the system at any time; "in the system" means waiting in the queue plus being served. Service is non-preemptive: once a server starts a customer, it serves that customer to completion. The service requirement of a customer is fixed when its service starts.

**Arrivals and balking.** Each arrival is a customer. When an arrival occurs, if 8 customers are already in the system (after all departures at that same instant have been processed, see *Order of processing*), the customer **balks**: it produces a `balk` event, leaves at once, and has no further effect. A balking customer never waits, never enters the queue, never is served and does not return. Otherwise the customer joins the back of the queue.

**Server 1.** Whenever Server 1 is idle and at least one customer is waiting, Server 1 immediately takes the customer at the front of the queue and starts serving that customer. This check is made when Server 1 becomes free (a departure from Server 1) and whenever a customer joins the queue.

**Server 2 (overflow).** Whenever Server 2 is idle and **at least 3 customers are waiting** in the queue at that moment (the front customer is one of them), Server 2 immediately takes the customer at the front of the queue and starts serving that customer. Customers in service are not waiting. Server 2 does not start a customer when fewer than 3 are waiting, even if Server 1 is busy. This check is made when Server 2 becomes free (a departure from Server 2) and whenever a customer joins the queue. Each check starts at most one customer. Once Server 2 has started a customer, it finishes that service, whatever the queue length becomes.

**Departures.** A customer departs at the end of its service. Its time in the system is its departure time minus its arrival time. The server it was serving becomes idle at that instant, and the start rule of that server (above) is then applied.

**Order of processing.** Events are processed in time order. Events at the same instant are processed in this order:
1. all departures, Server 1 before Server 2; after each departure, the start rule of the server that became free is applied;
2. all arrivals, in arrival order; for each arrival, the balking rule is applied first. If the customer joins the queue, the start rule of Server 1 is applied and then the start rule of Server 2.

No start rule is applied to the given starting state itself; start rules are applied only as a result of events. The system is not emptied between periods: the queue and the customers in service carry over to the next period.

**Outputs over a window `[t_start, t_stop)`.** The window contains the events with time `t` such that `t_start ≤ t < t_stop`.
- `y1`: mean time in system (minutes, departure time minus arrival time) of the customers who depart within the window; NaN if no customer departs within the window.
- `y2`: fraction of the window during which Server 2 is busy, that is, the time within the window between the start and the departure of each customer served by Server 2, divided by the window length.
- `n_balk`: number of balk events within the window.

### Input models

1. **Arrivals.** Customers arrive as a Poisson process whose rate is constant within each of the 16 half-hour periods of the day and differs between the periods. Use one rate per period (16 rates in total), the same on every day. All arrivals count, including those that will balk. The arrival process does not depend on the state of the system. To simulate the arrivals of a period, or of part of a period from `t_start` to `t_stop`, draw Poisson arrivals at the rate of that period. Because the process is memoryless, the first arrival after `t_start` is drawn afresh from the rate of the period.

2. **Service requirements.** Every customer, at either server, has a service requirement drawn when its service starts, independently, from one lognormal distribution: the requirement equals exp(X), where X is normal with mean μ and standard deviation σ (μ and σ on the log scale). The distribution does not vary by period or by server. Estimate μ and σ from the service requirements in the history.

3. **Remaining service of a customer already in service at `t_start`.** When the full service requirement of the customer is not given, let `e` be the service already received by `t_start`. Draw the full requirement from the lognormal distribution of item 2, conditional on exceeding `e`: with `F` the lognormal cumulative distribution function, draw `U` uniformly on `[F(e), 1)` and set the full requirement to `F⁻¹(U)`. The remaining service is the full requirement minus `e`. When the full requirement is given, use it instead.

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
