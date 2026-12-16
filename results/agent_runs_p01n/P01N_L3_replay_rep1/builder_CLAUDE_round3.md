# Task: build a simulation model of a help desk

You are a simulation modeler. Build a discrete-event simulation model of the help desk described below, using the historical data in `data/`. Write the model in `sim/`.

## Rules

- Work **only inside this folder**: `C:\TwinAutoRuns\P01N_L3_replay_rep1\builder`. Do not open, list, search or run anything outside it, for any reason. This includes the parent folder and any sibling folders.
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

The help desk has two servers, Server 1 and Server 2, and one first-come-first-served waiting queue. Customers are the only entities. The system is simulated one 30-minute period at a time; times inside a period are measured in minutes from the start of the period.

### Capacity and what counts as "in the system"

- At most 8 customers can be in the system at any time. A customer is in the system while he is waiting in the queue or being served by Server 1 or Server 2.
- Service is non-preemptive. A customer who starts service is served until his service requirement is complete; he is never moved and never interrupted.

### Arrivals and balking

- When a customer arrives at time t, count N = number waiting + number in service (both servers), just before the arrival is processed.
- If N = 8 or more, the customer balks: he leaves at once and never returns. Record a `balk` event for him (server none). He does not enter the queue and is counted in n_balk.
- Otherwise he is admitted: he joins the back of the queue. Record an `arrive` event for him. Then the dispatch rules below are applied.

### Dispatch rules (when a server starts a customer)

- Server 1 rule: if Server 1 is idle and at least one customer is waiting, Server 1 starts the customer at the front of the queue. He is removed from the queue.
- Server 2 rule: Server 2 is an overflow agent. If Server 2 is idle and at least 3 customers are waiting at that moment, Server 2 starts the customer at the front of the queue. He is removed from the queue. Once started, that service is completed; Server 2 is never interrupted.
- The rules are checked whenever a customer joins the queue and whenever a server becomes free (after a departure). Each time they are checked, apply the Server 1 rule first, then the Server 2 rule, using the queue length after the Server 1 start; repeat until neither rule starts a customer.
- When a server starts a customer, record a `start` event with the customer and that server number. Then the customer's service requirement applies (see Input models), and his departure time is the start time plus the requirement.

### Departures

- When a customer's service is complete at time t, he departs: record a `depart` event with the customer and the server number. The server becomes free. Then the dispatch rules are checked.
- The time in system of a customer is his departure time minus his arrival time.

### Order of processing at the same instant

- Events are processed in time order. At one instant, process all departures first (Server 1 before Server 2 if both depart at that instant), then arrivals in order of arrival. After each event, apply the dispatch rules as above.
- Events at `t_start` are processed in this same order, after the state at `t_start` has been set up as given.

### Outputs over the window [t_start, t_stop)

- `y1`: the mean time in system of the customers who depart in the window (departure time in [t_start, t_stop)). If no customer departs in the window, y1 is NaN.
- `y2`: the total time within the window during which Server 2 is serving a customer, divided by (t_stop − t_start). A service that is in progress at t_stop counts up to t_stop; one that starts at or after t_stop does not count.
- `n_balk`: the number of customers who balk in the window.
- A departure or balk at time t counts in the window only if t_start ≤ t < t_stop.

### State at t_stop

- The state consists of the waiting customers in queue order, and for each server either nothing or the customer in service with his arrival time, his elapsed service time (the time he has been in service up to t_stop) and his full service requirement.
- For a customer in service at t_stop, the full service requirement is the one given or drawn when he started; his elapsed time is the time from his start to t_stop, plus the elapsed time he already had at t_start if he started before t_start.

### Customers in service at t_start

- If a customer's full service requirement is given, his departure time is t_start + (total − elapsed). If this is 0, he departs at t_start.
- If his full service requirement is not given, draw it once, at t_start, from the service distribution of the Input models below, conditioned on exceeding his elapsed service time e: let F be the distribution function of that service distribution, draw u uniformly from the interval (F(e), 1), and set the full requirement to F⁻¹(u). His remaining service time is the full requirement minus e, and his departure time is t_start plus this remaining time. If e = 0, this is the unconditional distribution.

### Input models

#### Arrival process

- All arrivals, including customers who go on to balk, form one Poisson process: exponential interarrival times with a rate that is constant within each of the 16 half-hour periods of the day and may differ between periods. The same 16 rates apply on every day, and a period's rate does not change over the day within that period.
- Family: Poisson process with piecewise-constant rate over the 16 periods. Estimate the rate of each period from the recorded arrivals: the number of arrivals in that period over all recorded days divided by (number of days × 30 minutes).
- When arrivals are simulated for a period, they are generated from t_start onwards using that period's rate, with arrival times at or after t_stop not needed.

#### Service requirements

- The service requirement of every customer, for both servers, is drawn from one lognormal distribution with a single set of parameters for the whole day. It does not depend on the period, on the server or on the customer.
- Family: lognormal. The requirement X satisfies ln X ~ Normal(μ, σ²), so that X > 0. Estimate μ and σ by maximum likelihood from the recorded service requirements of all customers who started service in all recorded periods: μ is the mean of ln X and σ is the standard deviation of ln X, with divisor n.
- A service requirement is drawn when the customer starts service, unless it is given as an input.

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
