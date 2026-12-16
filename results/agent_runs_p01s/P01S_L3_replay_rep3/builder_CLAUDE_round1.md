# Task: build a simulation model of a help desk

You are a simulation modeler. Build a discrete-event simulation model of the help desk described below, using the historical data in `data/`. Write the model in `sim/`.

## Rules

- Work **only inside this folder**: `C:\TwinAutoRuns\P01S_L3_replay_rep3\builder`. Do not open, list, search or run anything outside it, for any reason. This includes the parent folder and any sibling folders.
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

**Entities and capacity.** A help desk has two servers, Server 1 and Server 2, and one queue. A customer arrives, waits in the queue if no server takes them at once, is served by one server, and departs. At most 7 customers can be in the system at any time. The number in system is the number of customers waiting in the queue plus the number in service on Server 1 or Server 2.

**Admission and balking.** When a customer arrives and the number in system is already 7, the customer balks: the customer leaves immediately, does not enter the queue, never returns, and is counted in `n_balk`. Otherwise the customer joins the tail of the queue. Balking customers have no other effect on the system.

**Queue discipline.** The queue is ordered by join time, earliest at the front. Customers are never reordered or removed except when a server starts them.

**Service.** Service is non-preemptive. When a server starts a customer, it draws that customer's service requirement (see *Input models*) and is busy for exactly that long; the customer then departs. Both servers use the same service-requirement distribution.

**Server 1 start rule.** Server 1 starts a customer when it is idle and the queue is not empty. It takes the customer at the front of the queue, the one who has waited longest. This rule is checked after each service completion and after each customer joins the queue (see *Order of processing*).

**Server 2 start rule.** Server 2 starts a customer only if, at that moment, it is idle and at least 5 customers are waiting in the queue. The waiting customers are counted after any join at that moment. When it starts, it takes the customer at the tail of the queue, the one who joined the queue most recently. Once Server 2 starts a service it finishes it; service is not interrupted. This rule is checked only at two moments: (a) when Server 2 completes a service and becomes free, and (b) immediately after a customer joins the queue. It is not checked at any other time.

**Order of processing.** The simulation processes events one at a time in time order. Events with the same time are processed in this order:
1. service completions, Server 1 before Server 2;
2. arrivals, in order of arrival (ties by customer id).

Each event is followed by the start rules as follows. After a completion of Server 1, apply the Server 1 start rule. After a completion of Server 2, apply the Server 1 start rule and then the Server 2 start rule. After an arrival that joins the queue, apply the Server 1 start rule and then the Server 2 start rule. An arrival that balks changes nothing. A customer that departs at time t frees its server at time t, before any arrival at time t is processed; so an arrival at time t sees the number in system after all completions at time t.

**Time window.** The simulation covers the window [t_start, t_stop). Events at times t with t_start ≤ t < t_stop are processed, in the order above; events at t_stop or later are not. The state at t_start is the state just before any event at t_start is processed. A customer in service at t_start with service time received so far e completes at the time that is its remaining service after t_start: if the service requirement is known, the remaining service is (total − e); otherwise it is drawn as described under *Remaining service at the start of the window*. A customer whose remaining service is 0 completes at t_start.

**Outputs over the window.**
- `y1`: the mean of (departure time − arrival time) over the customers who depart in the window. Arrival times of customers already in the system at t_start are the times given in the state (relative to the period start, possibly before t_start or negative). If no customer departs in the window, `y1` is NaN.
- `y2`: the length of time within the window during which Server 2 is serving a customer (from the start of each Server 2 service to its completion, clipped to the window), divided by (t_stop − t_start).
- `n_balk`: the number of arrivals in the window that balked.

### Input models

1. **Arrivals.** Customers arrive as a Poisson process whose rate changes at the period boundaries of the day. The day has 16 periods of 30 minutes each, numbered 0 to 15. In period p the arrival rate is a constant λ_p (customers per minute); the arrival process does not depend on the state of the system. Balking customers are included in the arrival process. Fit one rate λ_p for each period p, pooling the same period across all days in the data: λ_p = (total number of arrivals in period p over all days) / (30 × number of days). When arrivals are simulated for a window, generate the Poisson arrivals at the rate λ_p of the period, from t_start to t_stop, numbered 0, 1, 2, … in order of arrival.

2. **Service requirements.** Each service requirement is lognormally distributed with a location of 0: it is exp(μ + σZ), with Z a standard normal variable. The parameters μ and σ are common to both servers and to all periods; they are not allowed to vary by period. Fit μ and σ by maximum likelihood to all service requirements in the data (for example as the mean and standard deviation of the logarithms of the requirements). A service requirement is drawn when the service starts, independently of everything else.

3. **Remaining service at the start of the window.** When a customer is in service at t_start with service time e already received and the requirement not known (total not given), draw the requirement X from the same lognormal distribution conditioned on X > e, and the remaining service is X − e. Sample this by drawing U uniformly from the interval (F(e), 1), where F is the fitted lognormal distribution function, and setting X = F⁻¹(U); the remaining service is X − e. Use the generator provided for all randomness.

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
