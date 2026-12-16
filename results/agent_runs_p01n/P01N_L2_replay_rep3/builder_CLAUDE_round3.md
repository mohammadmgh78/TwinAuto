# Task: build a simulation model of a help desk

You are a simulation modeler. Build a discrete-event simulation model of the help desk described below, using the historical data in `data/`. Write the model in `sim/`.

## Rules

- Work **only inside this folder**: `C:\TwinAutoRuns\P01N_L2_replay_rep3\builder`. Do not open, list, search or run anything outside it, for any reason. This includes the parent folder and any sibling folders.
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
The help desk has two servers, Server 1 and Server 2, and one first-come-first-served queue. Time is in minutes from the start of the period.

### Logic

**Capacity.** At most 8 customers may be in the system at any moment. The number in system is the number of customers waiting in the queue plus the number in service.

**Arrivals and balking.** Each arrival time from the arrival process (see Input models) is an arrival. Customers are numbered in order of arrival; balking customers take a number too. At an arrival time t:
- If the number in system is already 8 or more, the customer balks: record a `balk` event at t, count one balk, and the customer leaves at once. It does not join the queue and does not return.
- Otherwise the customer joins the end of the queue: record an `arrive` event at t and keep the customer's arrival time t.

**Service.** Service is non-preemptive. A customer who starts service on a server at time s with service requirement S departs at time s + S, and the server is free from that time on. Record a `start` event (customer, server) at s and a `depart` event (customer, server) at s + S.

**Server 1's start rule.** Server 1 starts the customer at the head of the queue whenever Server 1 is free and the queue is not empty. This rule is checked when a customer joins the queue and when Server 1 becomes free (after its departure).

**Server 2's start rule.** Server 2 starts the customer at the head of the queue only if Server 2 is free and at least 3 customers are waiting in the queue at that moment. Customers in service are not counted as waiting. If Server 2 is free and fewer than 3 are waiting, it stays idle. This rule is checked when a customer joins the queue and when Server 2 becomes free (after its departure).

**Order of processing.** Events are processed in time order. Events at the same instant t are processed in this order:
1. All departures at t, Server 1's departure before Server 2's. Each departure records its `depart` event and frees its server; then the start rule of that server is checked (Server 1's rule after a Server 1 departure, Server 2's rule after a Server 2 departure).
2. All arrivals at t, in arrival order. Each arrival is admitted or balked as described above. If it joins the queue, Server 1's start rule is checked first and then Server 2's start rule, so Server 2 sees the queue length after Server 1 has taken its customer. A customer started by a rule is recorded with a `start` event at t, after the `arrive` event of the customer that caused the check.

Departures at t are processed before arrivals at t, so an arrival at the instant of a departure sees the departed customer as already gone.

**Starting state.** The simulation starts from the given state at t_start, before any event at t_start is processed. No start rule is applied to that state before the first event; the state is taken as given. Customers in service at t_start depart at t_start + (total − elapsed) when total is given, and otherwise as described under Input models. A customer with total − elapsed = 0 departs at t_start.

**Stopping.** Process every event at a time t with t_start ≤ t < t_stop, in the order above. Events at t_stop or later are not processed. For a customer still in service at t_stop, `elapsed` is the service received up to t_stop and `total` is the full service requirement.

**Outputs over [t_start, t_stop).**
- `y1`: the mean of (departure time − arrival time) over the customers who depart at a time in [t_start, t_stop). Customers already in the system at t_start use their recorded arrival time. It is NaN if no customer departs in the window.
- `y2`: the total time within [t_start, t_stop) during which Server 2 is serving a customer, divided by (t_stop − t_start).
- `n_balk`: the number of `balk` events in [t_start, t_stop).

### Input models

**Arrival process.** A Poisson process whose rate changes between the 16 periods of the day. In period p (p = 0, …, 15) arrivals occur at a constant rate λ_p per minute; the process is independent across periods and independent of service. Balking customers are arrivals of this process. Fit one rate per period by maximum likelihood: λ_p = N_p / (D × 30), where N_p is the number of arrival times in period p over all days in the data, including balked customers, and D is the number of days in the data. To simulate arrivals in a window [t_start, t_stop) of period p, draw successive exponential gaps with mean 1/λ_p starting at t_start, and keep the arrival times that are before t_stop. The first arrival after t_start is drawn the same way.

**Service requirements.** A lognormal distribution: the service requirement S satisfies ln S ~ Normal(mu, sigma^2), with one pair of parameters (mu, sigma) for both servers, for every period and every day. Fit by maximum likelihood: mu = the mean of ln S_i and sigma = the standard deviation of ln S_i with divisor n, over all service values in the data. A simulated service requirement is drawn when service starts: S = exp(mu + sigma × Z), Z standard normal, unless the fixed service list supplies it.

**Remaining service at t_start.** For a customer in service at t_start whose total is not given, the service requirement is conditioned on exceeding the elapsed time, because the customer is still in service. Let F be the lognormal cumulative distribution function with the fitted parameters. Draw U uniformly on (F(elapsed), 1) and set total = F^-1(U). The remaining requirement is total − elapsed, and nothing else is drawn. For a customer whose total is given, the remaining requirement is total − elapsed and nothing is drawn.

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
