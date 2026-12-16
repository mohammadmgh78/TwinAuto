# Task: build a simulation model of a help desk

You are a simulation modeler. Build a discrete-event simulation model of the help desk described below, using the historical data in `data/`. Write the model in `sim/`.

## Rules

- Work **only inside this folder**: `C:\TwinAutoRuns\P01S_L3_replay_rep2\builder`. Do not open, list, search or run anything outside it, for any reason. This includes the parent folder and any sibling folders.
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

**Entities and capacity.** The help desk has two servers, Server 1 and Server 2, and one queue. At most 7 customers can be in the system at any time. The number of customers in the system is the number waiting in the queue plus the number in service at Server 1 and Server 2. Both servers serve customers with the same service-time distribution (see *Input models*).

**Arrivals and balking.** Each arrival time from the arrival model is one customer arrival. When a customer arrives and 7 customers are already in the system, the customer balks: it leaves at once, does not join the queue, and is counted in `n_balk`. Otherwise the customer joins the back of the queue.

**Service.** Service is non-preemptive. A customer who starts service at time `s` with service requirement `x` departs at time `s + x` and keeps its server until then. A server is busy from the start of a customer's service until that customer departs.

**Server 1 rule.** Whenever Server 1 is idle and the queue is not empty, Server 1 takes the customer at the front of the queue (the customer who has waited longest) and starts its service at the current time.

**Server 2 rule.** Server 2 starts a customer only if at least 5 customers are waiting in the queue at that moment. This check is made at exactly two moments:
- (a) when Server 2 completes a service and becomes free;
- (b) when a customer joins the queue, after that customer has been added.

At a check, if Server 2 is idle and at least 5 customers are waiting, Server 2 takes the customer who joined the queue most recently (the customer at the back of the queue), removes it from the queue and starts its service at the current time. Server 2 starts at most one customer per check. No other event makes this check, in particular a customer taken from the queue by Server 1 does not trigger it.

**Order of processing at the same instant.** Events at the same time `t` are processed in this order:
1. Every service completion at time `t`, one at a time (Server 1's completion first if both occur at `t`). Each completion records the departure and frees its server. Then apply the Server 1 rule. If the completing server was Server 2, also make check (a) for Server 2.
2. Every arrival at time `t`, one at a time, in arrival order. For each arrival, use the number in system at that moment (after step 1 and after earlier arrivals at `t`): balk if it is 7, otherwise join the back of the queue. After an admitted arrival, apply the Server 1 rule, then make check (b) for Server 2.

Nothing else happens at time `t` beyond the starts and departures caused by these steps.

**Recorded events.** An admitted customer has an `arrive` event at its arrival time; a balking customer has a `balk` event at its arrival time. Each start of service is a `start` event with the server number, at the start time. Each completion is a `depart` event with the server number, at the completion time.

**Outputs.** All outputs are computed over the window `[t_start, t_stop)`.
- `y1`: the mean of (departure time minus arrival time) over the customers who depart in the window, where a departure at time `t` is in the window if `t_start <= t < t_stop`. Balking customers are excluded. If no customer departs in the window, `y1` is NaN.
- `y2`: the total length of time within the window during which Server 2 is busy, divided by `t_stop - t_start`. A service of Server 2 that is in progress at `t_start` is counted from `t_start`.
- `n_balk`: the number of customers who balk in the window.

### Input models

**Arrivals.** Customers arrive as a Poisson process whose rate depends only on the period of the day. There is one separate homogeneous Poisson rate `lambda_p` (customers per minute) for each period `p` = 0, …, 15, the same on every day. The arrival processes of different periods are independent, and arrivals do not depend on the system state or on service requirements. Balking customers count as arrivals. Fit each `lambda_p` by maximum likelihood from the arrivals (balking customers included) recorded in period `p` on all days in the data folder. To simulate arrivals on an interval `[t_start, t_stop)` of period `p`, generate a homogeneous Poisson process of rate `lambda_p` on that interval; the arrivals before `t_start` are already in the state and must not be regenerated. Arrival times are in minutes from the period start.

**Service requirements.** Each service requirement is lognormal: `X = exp(mu + sigma * Z)`, where `Z` is a standard normal variable and `mu`, `sigma` are fixed parameters with no location (shift) parameter. There is one pair `(mu, sigma)` for all periods and both servers. Fit `mu` and `sigma` by maximum likelihood from all service requirements in the `service` lists of all periods in the data folder. Draw a fresh requirement for each customer when it starts service, independently of everything else.

**Remaining service of a customer already in service.** When the state gives a customer in service with `total` = None and elapsed service `e`, its remaining service is `R = X - e`, where `X` is lognormal conditioned on `X > e`. To draw it, let `F` be the lognormal distribution function with the fitted parameters, draw `U` uniformly on `(F(e), 1)`, set `X = F^{-1}(U)` and `R = X - e`. If `e = 0`, this is an unconditional lognormal draw. A customer whose total service is set to `e + R` must depart at time `t_start + R`.

All randomness is drawn from the `rng` passed to the simulator.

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
