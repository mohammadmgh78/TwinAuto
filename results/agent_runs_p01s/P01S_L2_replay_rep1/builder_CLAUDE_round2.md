# Task: build a simulation model of a help desk

You are a simulation modeler. Build a discrete-event simulation model of the help desk described below, using the historical data in `data/`. Write the model in `sim/`.

## Rules

- Work **only inside this folder**: `C:\TwinAutoRuns\P01S_L2_replay_rep1\builder`. Do not open, list, search or run anything outside it, for any reason. This includes the parent folder and any sibling folders.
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

A help desk has two servers, Server 1 and Server 2, and one queue. All times are in minutes from the start of the period. A period lasts 30 minutes. A simulation call covers the window [t_start, t_stop) of a period: events at time t with t_start ≤ t < t_stop are processed, and nothing at t_stop or later.

### Logic

**Entities and capacity.** A customer is in the system from its arrival until its departure. At most 8 customers are in the system at any time, where the customers in the system are those waiting in the queue plus those in service.

**Arrivals and balking.** Each arrival time of the arrival process (see Input models) is one arrival. Let N be the number of customers in the system just before the arrival is processed. If N = 8, the arriving customer balks: it leaves immediately, does not return, has a balk event, and is counted in n_balk. Otherwise the customer is admitted: it joins the tail of the queue at its arrival time.

**Queue.** The queue holds the waiting customers in the order in which they joined it. The head of the queue is the waiting customer who joined earliest.

**Server 1 start rule.** If Server 1 is idle and the queue is not empty, Server 1 takes the head of the queue (the customer who has waited longest) and starts its service at the current time.

**Server 2 start rule.** If Server 2 is idle and at least 3 customers are waiting in the queue, Server 2 takes the head of the queue (the customer who has waited longest) and starts its service at the current time. Otherwise it stays idle. The count is of waiting customers only, not of customers in service; a customer who has just joined the queue counts.

**Service.** A customer whose service starts at time s with service requirement X departs at time s + X. Service is non-preemptive: once started it runs to completion, whatever the state of the queue or of the other server. When a customer departs, its server becomes idle at that instant.

**When the start rules are checked.** After every event that changes the state (each departure, each admitted arrival, and each event at t_start), the two start rules are applied in this order: first the Server 1 start rule, then the Server 2 start rule. Balked arrivals change nothing and need no check. At most one customer is started by each rule per check.

**Order of processing at the same instant.** At one instant, first process all departures due at that instant, Server 1's before Server 2's, each followed by the start rules. Then process all arrivals due at that instant, in order of arrival, each followed by the start rules. Thus a departure at time t frees its server before any arrival at time t is judged, so an arrival at t sees the customer who departed at t as no longer in the system.

**The given state at t_start.** The given state is the state just before any event at t_start. A customer in service with total service time known and elapsed service equal to it departs at t_start. The events at t_start are processed in the order above.

**Service of customers in service at t_start.** A customer in service at t_start with elapsed service e departs at t_start + (X − e), where X is its service requirement: the given total if it is known, otherwise drawn as described under Input models. If the remaining service X − e is zero or negative (for example from rounding in a given state), the customer departs at t_start.

**Outputs over the window [t_start, t_stop).**
- y1: the mean of (departure time − arrival time), in minutes, over the customers who depart in the window. The arrival time of a customer already in the system at t_start is its arrival time in the given state. y1 is NaN if no customer departs in the window.
- y2: the total length of the time in the window during which Server 2 is busy (from the start of its service to its departure, clipped to the window), divided by (t_stop − t_start).
- n_balk: the number of arrivals in the window that balk.

### Input models

**1. Arrival process.** Arrivals form a Poisson process whose rate is piecewise constant over the 16 half-hour periods of the day: during period p (p = 0, …, 15) the rate is λ_p arrivals per minute, and the same rates apply on every day. Arrivals counted here are all arrivals, including those that balk. Each period has its own rate λ_p; the rates are not otherwise linked. Fit: one rate per period, by maximum likelihood, from the arrival times of that period pooled over all recorded days (the number of arrivals divided by the total observed minutes of that period). Simulation: when arrivals are simulated for a period, draw exponential interarrival times with rate λ_p, starting from t_start, and keep the arrival times below min(t_stop, 30). Because the exponential distribution is memoryless, no further state of the arrival process needs to be carried across t_start.

**2. Service requirements.** Each customer's service requirement X is lognormal: X = exp(μ + σZ), where Z is a standard normal variable, so that log X is normal with mean μ and standard deviation σ. There is no shift. The same distribution applies to both servers and to every period; μ and σ do not vary by period. Fit: μ and σ by maximum likelihood, that is the mean and the standard deviation (divisor n) of log(service requirement), pooled over all recorded service requirements of days 1–15 and all periods. The requirement of each customer is drawn independently when its service starts, unless it is given.

**3. Remaining service of a customer in service at t_start.** When the total service requirement of a customer in service at t_start is not given, and its elapsed service is e, draw it from the lognormal distribution of item 2 conditioned on X > e: draw U uniformly between F(e) and 1, where F is the lognormal cumulative distribution function with the fitted μ and σ, and set X = F⁻¹(U). The remaining service is X − e, so the customer departs at t_start + X − e.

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
