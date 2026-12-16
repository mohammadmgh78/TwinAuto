# Task: build a simulation model of a help desk

You are a simulation modeler. Build a discrete-event simulation model of the help desk described below, using the historical data in `data/`. Write the model in `sim/`.

## Rules

- Work **only inside this folder**: `C:\TwinAutoRuns\P01S_L1_replay_rep2\builder`. Do not open, list, search or run anything outside it, for any reason. This includes the parent folder and any sibling folders.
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

The help desk has two servers, Server 1 and Server 2, and one first-come-first-served (FCFS) queue. Time is in minutes from the start of the period being simulated. The day is split into 16 periods of 30 minutes each, numbered 0 to 15.

### Logic

**Entities and capacity.** Customers arrive, wait in one FCFS queue, and are served by Server 1 or Server 2. At most 8 customers may be in the system at any time. A customer is in the system from his arrival until his departure: he is either waiting in the queue or being served on one of the two servers.

**Admission (balking).** When a customer arrives at time t, first count the customers in the system just before t (after all departures at t, see Order of processing). If there are already 8, the customer balks: he leaves at once, the event is recorded as `balk`, and he has no further effect. He does not return. Otherwise he is admitted: he joins the end of the queue and the event is recorded as `arrive`. Then the server rules below are applied.

**Server 1 rule.** Whenever Server 1 is idle and the queue is not empty, Server 1 takes the customer at the head of the queue and starts his service at that instant. This rule is checked after every event (an admitted arrival or a departure). Consequently, a customer who arrives while Server 1 is idle and the queue is empty starts service on Server 1 at once, without waiting in the queue.

**Server 2 rule.** Server 2 starts a customer only if at least 5 customers are waiting in the queue at that moment. The rule is checked only at these two moments:
- (a) when Server 2 becomes free, that is, at the instant its service ends;
- (b) when a customer joins the queue (an admitted arrival that did not start on Server 1 under the Server 1 rule). The count of 5 includes that customer.

At a check, if Server 2 is idle and at least 5 customers are waiting, Server 2 takes the customer at the head of the queue and starts his service at that instant. Otherwise nothing happens. Server 2 never takes a waiting customer at any other moment; in particular, the rule is not checked when Server 1 becomes free or when a customer departs from Server 1. Once Server 2 has started a customer, it serves him to completion.

**Service.** Service is non-preemptive. A customer who starts service on a server keeps that server until his full service requirement has elapsed; then he departs and the server becomes idle. Both servers use the same service-requirement distribution (see Input models). The service requirement of a customer is fixed when his service starts.

**Departure.** When a customer's service ends, he leaves the system (event `depart`, with his server), the server becomes idle, and the server rules are applied as described above.

**Order of processing.** Events are processed in time order. Events at the same instant are processed in this order:
1. all departures at that instant, Server 1's before Server 2's if both occur at the same instant; each departure is followed by the server rules;
2. all arrivals at that instant, in order of arrival time, ties broken by customer id; each arrival is handled by the admission rule and then the server rules.

For an admitted arrival that is started at once on Server 1, the events are `arrive` and then `start` at the same time. The balk check of an arrival uses the state after all departures at that instant and before that arrival.

**Initial state.** The simulation starts at `t_start` with the state given as input. The customers in that state count towards the 8-customer limit and follow all rules. Their arrival times are the times given in the state, which may be negative (they arrived in an earlier period). Customers already in service at `t_start` keep the server they are on. A customer whose remaining service is zero departs at `t_start`, and that departure is processed in the usual order.

**Window.** The simulation processes every event at a time t with `t_start <= t < t_stop`. Events at `t_stop` or later are not processed.

**Outputs.** Over the window `[t_start, t_stop)`:
- `n_balk`: the number of `balk` events in the window.
- `y1`: the mean of (departure time − arrival time) over the customers whose `depart` event is in the window. The arrival time of a customer from the initial state is the time given in the state. `y1` is NaN if no customer departs in the window.
- `y2`: the total time within the window during which Server 2 is serving a customer, divided by `t_stop − t_start`. Server 2 is serving from the instant it starts a customer until that customer departs, or until `t_stop` if it has not yet departed. A customer already in service at `t_start` on Server 2 counts from `t_start`.

**Recorded events and state.** When `record` is requested, every processed event is listed in processing order as `arrive`, `balk`, `start` or `depart`, with its time relative to the period start, its customer id and, for `start` and `depart`, its server. The end state is the state at `t_stop`: the queue (arrival times, front first), and for each server the customer's arrival time, the time elapsed in service up to `t_stop`, and the full service requirement.

### Input models

**1. Arrivals (all customers, including those who balk): Poisson process with one constant rate per period.** Within each of the 16 periods of the day, arrivals form a homogeneous Poisson process with its own rate λ_p, in customers per minute, the same on every day. The arrival process does not depend on the state of the system or on the service requirements.
- Parameters: one rate λ_p for each period p = 0, ..., 15. Fit each λ_p by maximum likelihood from all days in the data: the total number of arrivals in period p divided by the total number of minutes of period p observed.
- Simulation when the arrivals are not fixed: starting at `t_start`, generate arrivals with interarrival times drawn from an exponential distribution with mean 1/λ_p, using the rate of the period being simulated, until `t_stop`. Arrivals earlier than `t_start` are not generated. Customer ids of simulated arrivals are 0, 1, 2, ... in order of arrival.

**2. Service requirements (both servers, all periods): lognormal.** The service requirement S of each customer is lognormal: ln S is normal with mean μ and standard deviation σ. One pair (μ, σ) applies to all customers, on both servers and in all periods.
- Parameters: fit μ and σ by maximum likelihood to the service requirements of all customers in the data, pooled over servers and periods (equivalently, μ and σ are the mean and standard deviation of ln S over those values).
- Simulation of a new service requirement: S = exp(μ + σZ), where Z is a standard normal variate drawn from `rng`.
- Remaining service of a customer already in service at `t_start` whose full requirement is not given (`total` is None), with elapsed service e: draw his full requirement S from the lognormal distribution conditioned on S > e. Let F(x) = Φ((ln x − μ)/σ) for x > 0, where Φ is the standard normal distribution function, and set F(0) = 0. Let u = F(e), draw U uniform on (0, 1) from `rng`, and set S = exp(μ + σ·Φ⁻¹(u + U·(1 − u))). The remaining service is S − e. Do this once per such customer at `t_start`, processing Server 1's customer before Server 2's, so that `total` can be filled in for the recorded end state.
- Fixed service requirements (when the `service` input is given): the customers who start service in the window take the given requirements in order of their start; when these run out, further requirements are drawn as above.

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
