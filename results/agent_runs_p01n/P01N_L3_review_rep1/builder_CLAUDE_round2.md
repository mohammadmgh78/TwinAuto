# Task: build a simulation model of a help desk

You are a simulation modeler. Build a discrete-event simulation model of the help desk described below, using the historical data in `data/`. Write the model in `sim/`.

## Rules

- Work **only inside this folder**: `C:\TwinAutoRuns\P01N_L3_review_rep1\builder`. Do not open, list, search or run anything outside it, for any reason. This includes the parent folder and any sibling folders.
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

**Entities and capacity.** A help desk has two servers, Server 1 and Server 2, and one first-come-first-served queue. At most 8 customers can be in the system at once: 6 waiting in the queue plus the 2 customers being served, one by each server. A customer is in the system while waiting in the queue or while being served by either server.

**Arrivals and balking.** When a customer arrives, first count the customers in the system just before this arrival is processed. If the count is 8 or more, the customer balks: they leave at once, do not join the queue, and are counted in `n_balk`. Otherwise the customer joins the back of the queue, and the start checks below are made. Balking customers are still arrivals for the arrival input model.

**Service.** Service is non-preemptive. A customer who starts service on a server stays on that server until its service requirement is complete; it then departs and the server becomes idle. Each customer's service requirement is drawn when its service starts (see Input models).

**Start rules.** Waiting customers are the customers in the queue. Customers being served are not waiting.
- Rule 1 (Server 1): if Server 1 is idle and at least one customer is waiting, Server 1 starts the customer at the front of the queue, who leaves the queue.
- Rule 2 (Server 2, overflow): if Server 2 is idle and at least 3 customers are waiting at that moment (the customer at the front of the queue counts as one of them), Server 2 starts the customer at the front of the queue. Once started, its service runs to completion.

**When each rule is checked.** No other event checks a rule.
- Server 1 completes a service: check Rule 1.
- Server 2 completes a service: check Rule 2.
- A customer joins the queue (an arrival that does not balk): check Rule 1, then Rule 2.

**Order of processing at one instant.** Events at the same time are processed in this order, and each event together with the rule checks it triggers is finished before the next event starts:
1. service completions, Server 1 before Server 2;
2. arrivals, in order of time (ties in the order in which the arrivals are listed).

So a completion and an arrival at the same instant are handled completion first, and the arriving customer sees the freed place.

**Start of a window.** Simulation begins at `t_start` from the given state. Before processing any event at `t_start`, check Rule 1 and then Rule 2 on that state. Then process the events at `t_start` in the order above. A customer in service whose remaining service is zero departs at `t_start`.

**Customers present at the start of a window.** Waiting customers keep the queue order and arrival times given in the state. A customer in service keeps the elapsed service time given in the state, and its service ends at `t_start` plus its remaining service. If its total requirement is given, the remaining service is the total minus the elapsed time; otherwise the remaining service is drawn as described under Input models.

**Outputs over a window** `[t_start, t_stop)`, that is, the events at times `t` with `t_start ≤ t < t_stop`:
- `y1`: the mean of (departure time minus arrival time) over the customers who depart in the window. Arrival times are in minutes from the period start and may be negative for customers who arrived in an earlier period. `y1` is NaN if no customer departs in the window.
- `y2`: the total time within the window during which Server 2 is serving a customer, divided by `t_stop - t_start`.
- `n_balk`: the number of arrivals in the window that balk.

### Input models

**1. Arrivals (all arrivals, including those that balk).** A Poisson process whose rate is constant within each half-hour period. The rate does not depend on the system state or on the day. Family: Poisson process, so interarrival times are exponential. There is one rate per period `p` = 0 to 15, in customers per minute, shared by all days. Simulate arrivals in a window with the rate of the period in which they occur; because the process is memoryless, arrivals can be drawn from `t_start` onward. Fit each period's rate separately: the number of arrivals recorded in that period over all days, divided by the total minutes observed in that period over all days.

**2. Service requirements (both servers).** Lognormal: the natural logarithm of a service requirement is normally distributed with mean `m` and standard deviation `s`. Use the same `m` and `s` for both servers, all periods and all days; do not make them depend on the period or the server. Fit `m` and `s` by maximum likelihood to the natural logarithms of all recorded service requirements pooled over all periods and both servers (`m` is the mean of the logarithms, `s` is their standard deviation with divisor n). Every service requirement of a customer who starts service is drawn independently from this lognormal.

For a customer already in service at `t_start` whose total requirement is not given, draw the total requirement from the lognormal conditioned on exceeding the elapsed service `e` of that customer: let `F` be the lognormal distribution function, draw `u` uniformly from the interval `(F(e), 1)`, and set the total to `F⁻¹(u)`. Its remaining service is the total minus `e`. Do not use an exponential draw for this, because the lognormal is not memoryless.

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
