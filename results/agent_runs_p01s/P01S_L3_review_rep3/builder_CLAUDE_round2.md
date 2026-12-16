# Task: build a simulation model of a help desk

You are a simulation modeler. Build a discrete-event simulation model of the help desk described below, using the historical data in `data/`. Write the model in `sim/`.

## Rules

- Work **only inside this folder**: `C:\TwinAutoRuns\P01S_L3_review_rep3\builder`. Do not open, list, search or run anything outside it, for any reason. This includes the parent folder and any sibling folders.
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

The system is a help desk with two servers, Server 1 and Server 2, and one waiting queue. Customers arrive, wait if necessary, and are served once each. Time is in minutes. The day is split into 16 half-hour periods, numbered 0 to 15; period p covers the minutes [0, 30) of that period when measured from the period start.

### Logic

**Entities and capacity.** A customer is in the system from arrival until departure. At most 8 customers may be in the system at any time, counting the customers waiting in the queue and the customers in service (on Server 1 and on Server 2 together). The number in the system is N = (number waiting) + (number in service).

**Arrivals and balking.** When a customer arrives at time t:
- if N = 8, the customer balks: it leaves at once, never enters the queue, never receives service, and is counted in n_balk. A balk has no other effect on the system;
- otherwise (N ≤ 7) the customer joins the tail of the queue.

**Queue discipline.** The queue is ordered by arrival. Customers wait in it until a server takes them. Both servers take the customer at the head of the queue (the one who has waited longest), so the queue is first-come, first-served. Nobody leaves the queue except by being taken by a server.

**Service.** Service is non-preemptive. When a customer starts service at time s, its service requirement S is the value given by the service input model (see Input models). The customer departs at time s + S and the server becomes free at that moment. Both servers draw service requirements from the same distribution.

**Server 1 rule.** Whenever Server 1 is idle and the queue is not empty, Server 1 removes the customer at the head of the queue (the customer who has waited longest) and starts that customer's service at the current time. Server 1 is checked at each of the two triggers below: when it becomes free (completes a service), and when a customer joins the queue.

**Server 2 rule (overflow).** Server 2 starts a customer only when it is idle and at least 3 customers are waiting in the queue at that moment. When it starts, it removes the customer at the head of the queue (the customer who has waited longest, as Server 1 does) and starts that customer's service at the current time. Once Server 2 starts a customer, it completes that service; it is never interrupted. Server 2 is checked at exactly two triggers:
1. Server 2 becomes free (completes a service);
2. a customer joins the queue (an arrival that is not balked).
If Server 2 is idle at a check and fewer than 3 customers are waiting, it does nothing and stays idle until the next trigger. Server 2 is not checked when a customer balks or when Server 1 takes a customer from the queue.

**Order of processing.** Events are processed in time order. When several events occur at the same instant, they are processed in this order:
1. Service completions, Server 1 first, then Server 2. For each completion: the customer departs and the server becomes free; then the server's rule is applied (for Server 1, the Server 1 rule; for Server 2, the Server 2 rule).
2. Arrivals, one at a time in order of arrival. For each arrival: decide balk or join; if it joins, apply the Server 1 rule (which takes the customer at the head of the queue if Server 1 is idle), then apply the Server 2 rule (using the number waiting at that moment, after the Server 1 rule has been applied).

Within a single event, the rules are applied as described above and nothing else happens at that instant.

**Outputs over a window [t_start, t_stop) of a period.** All outputs refer only to events whose time t satisfies t_start ≤ t < t_stop.
- Time in system of a customer: departure time minus arrival time (waiting time plus service time).
- `y1`: mean time in system of the customers who depart in the window; NaN if no customer departs in the window.
- `y2`: the fraction of the window during which Server 2 is serving a customer, i.e. the total length of the time intervals within the window in which Server 2 is in service, divided by (t_stop − t_start).
- `n_balk`: the number of arrivals in the window that balk.

### Input models

**1. Arrivals (stochastic).** Customers arrive according to a non-homogeneous Poisson process with a piecewise-constant rate: there is one rate per half-hour period p (p = 0, …, 15), constant within that period and the same on every day. Arrivals do not depend on the state of the system; balked customers are arrivals too.
- Family: Poisson process with the piecewise-constant rate described above; within a period the inter-arrival times are exponential.
- Fitting: one rate per period, estimated by maximum likelihood from the arrival counts of that period over all recorded days (the rate is the average number of arrivals in that period per minute), counting every arrival including those that balked. Do not pool periods.
- Simulation: when arrivals are simulated over a window, draw exponential inter-arrival times with the rate of that period, starting at t_start (the first arrival after t_start is drawn from t_start, because the process is memoryless). Keep the arrivals with time less than t_stop, and never generate arrivals in a later period.

**2. Service requirements (stochastic).** Every customer's service requirement is drawn from one lognormal distribution, the same for Server 1 and Server 2, for every period and every day. The service requirement S = exp(μ + σ Z), where Z is a standard normal random variable, with μ and σ constant.
- Family: lognormal.
- Fitting: μ and σ are estimated by maximum likelihood from the logarithms of all recorded service requirements, pooled over all periods and days (the mean and standard deviation of the logarithms).
- Simulation of a new service start: when a customer starts service and its service requirement is not given, draw S from the lognormal distribution above, independently of everything else.
- Simulation of a customer already in service at t_start whose total requirement is not given: the total requirement must be larger than the service already received, `elapsed`. Draw the total from the lognormal distribution conditioned on being larger than `elapsed` (for example by drawing U uniformly on the interval from F(elapsed) to 1, where F is the lognormal cumulative distribution function, and taking the total as F⁻¹(U)); the remaining service time is that total minus `elapsed`. A customer with zero remaining service departs at t_start. When the simulation needs the total requirement of a customer in service (for example to report the state at t_stop), use this drawn total.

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
