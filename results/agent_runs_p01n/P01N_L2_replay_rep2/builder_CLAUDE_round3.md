# Task: build a simulation model of a help desk

You are a simulation modeler. Build a discrete-event simulation model of the help desk described below, using the historical data in `data/`. Write the model in `sim/`.

## Rules

- Work **only inside this folder**: `C:\TwinAutoRuns\P01N_L2_replay_rep2\builder`. Do not open, list, search or run anything outside it, for any reason. This includes the parent folder and any sibling folders.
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

### Entities, capacity and servers

- Customers arrive at a help desk that has two servers, Server 1 and Server 2, and one queue shared by both.
- At most 8 customers can be in the system. The number in the system is the number of customers waiting in the queue plus the number being served (0, 1 or 2).
- Each server serves one customer at a time. Service is non-preemptive: a customer who starts service is served until completion.

### Queue

- The queue is first come, first served. It holds only waiting customers, not customers in service. Each waiting customer keeps its arrival time.

### Arrivals and balking

- When an arrival occurs at time t, let N be the number of customers in the system just before it.
- If N = 8, the customer balks: it leaves at t, never joins the queue, is never served and does not return. Record a `balk` event for it. It counts in `n_balk`.
- If N < 8, the customer is admitted: it joins the end of the queue with arrival time t, and the start rules below are then applied.
- Balking customers are arrivals too: they take an id in the arrival order.

### Start rules (when each server takes a customer)

- **Rule S1 (Server 1).** If Server 1 is idle and the queue is not empty, it takes the customer at the head of the queue and starts its service at once. Rule S1 is checked when Server 1 becomes idle (after its own departure) and when a customer joins the queue.
- **Rule S2 (Server 2).** If Server 2 is idle and at least 3 customers are waiting in the queue at that moment, it takes the customer at the head of the queue and starts its service at once; otherwise it stays idle. Rule S2 is checked when Server 2 becomes idle (after its own departure) and whenever a customer joins the queue. The count of waiting customers includes a customer that has just joined. Rule S2 is not checked at any other moment, in particular not when Server 1 finishes a customer and takes the next one.
- When a customer joins the queue, rule S1 is checked first, then rule S2. A departure from Server 1 checks only rule S1. A departure from Server 2 checks only rule S2.
- Once a customer has started on a server, it is served by that server until it completes; the start rules are not applied to it again.
- When a customer starts service on a server at time t, record a `start` event with that server and the customer's id. Its service requirement is drawn as described under *Input models*. It completes at t plus its service requirement, and at that time record a `depart` event with the same server.

### Order of processing

- Events are processed in time order.
- Events at the same instant are processed in this order: first departures, Server 1 before Server 2; then arrivals, in id order.
- After each event, the start rules that the event triggers are applied at once, in the order given above. A customer that starts service at an instant is recorded with a `start` event at that instant.

### Given state at t_start

- Take the state as given, just before any event at t_start is processed. Then, before the events at t_start:
  - if Server 1 is idle and the queue is not empty, apply rule S1 at t_start;
  - if Server 2 is idle and at least 3 customers are waiting, apply rule S2 at t_start.
- A customer in service whose total is given completes at t_start + (total − elapsed). If total − elapsed ≤ 0, it departs at t_start, processed as a departure at t_start.
- A customer in service whose total is None: its remaining service is drawn at t_start from the service distribution conditioned on exceeding its elapsed time (see *Input models*), and it completes at t_start + the drawn remaining time.

### Window and fixed inputs

- Simulate from t_start and process every event at time t with t_start ≤ t < t_stop. Events at t_stop or later are not processed.
- If `fixed['arrivals']` is given, use exactly those times. Skip arrivals before t_start; process arrivals at t_start and later that are before t_stop. Customer ids are the positions in the list (0, 1, 2, …), counting balking customers.
- If `fixed['service']` is given, its values are used in order for the customers who start service at or after t_start. When the list is exhausted, draw further service requirements from the service distribution.
- Customers already in the system at t_start keep the ids given in the state (or the default ids described in the interface).

### Outputs over [t_start, t_stop)

- `y1`: the mean of (departure time − arrival time) over the customers whose departure time t satisfies t_start ≤ t < t_stop. It is NaN if there are none.
- `y2`: the total length of time within [t_start, t_stop) during which Server 2 is serving a customer, divided by (t_stop − t_start). A service on Server 2 runs from its start time (or t_start for a customer already in service at t_start) to its completion, or to t_stop if it has not completed by then. If t_stop = t_start, y2 = 0.
- `n_balk`: the number of `balk` events with t_start ≤ t < t_stop.
- All times are in minutes measured from the start of the period.

### Input models

1. **Arrivals: non-homogeneous Poisson process, one constant rate per half-hour period.** Within period p (p = 0 to 15) the arrivals form a Poisson process with rate λ_p customers per minute, the same on every day. Fit one λ_p for each of the 16 periods: the number of arrivals in period p across all days in the data (balking customers included), divided by the total observed minutes of period p (30 × number of days). Arrivals do not depend on the state of the system. To simulate from t_start: draw independent exponential interarrival times with rate λ_p, restarting the draw at t_start, and keep generating within the period up to minute 30. Number the simulated arrivals 0, 1, 2, … in order.

2. **Service requirements: lognormal distribution, one set of parameters for both servers.** Every customer who starts service on either server draws a new service requirement, independently, from one lognormal distribution: the requirement in minutes is exp(M + S·Z), where Z is a standard normal draw, M is the mean of the natural logarithm of the requirement and S is its standard deviation. M and S are the same for both servers, in every period and on every day. Fit M and S by maximum likelihood from all service requirements in the data (the mean and the standard deviation of the logarithms of the service values). For a customer already in service at t_start whose total is None, with elapsed time e: let F be the lognormal distribution function with the fitted M and S, draw u uniformly from the interval (F(e), 1), and set the total requirement to F⁻¹(u); its remaining service is total − e, and it completes at t_start + remaining. Use the same rng for all these draws.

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
