# Task: build a simulation model of a help desk

You are a simulation modeler. Build a discrete-event simulation model of the help desk described below, using the historical data in `data/`. Write the model in `sim/`.

## Rules

- Work **only inside this folder**: `C:\TwinAutoRuns\P01S_L1_replay_rep1\builder`. Do not open, list, search or run anything outside it, for any reason. This includes the parent folder and any sibling folders.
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

**What the system is.** A help desk has two servers, Server 1 and Server 2, and one waiting queue, served first come, first served. Times are in minutes from the start of the period. The system holds at most 8 customers at any time. A customer is "in the system" from arrival until departure; it is either waiting in the queue or being served by one of the two servers.

**Arrivals and balking.** Every arrival is a customer, processed in order of arrival time. When a customer arrives and the number of customers in the system is already 8, the customer balks: it leaves at once, does not join the queue, and does not return. A balking arrival produces a `balk` event and no `arrive` event, and it is counted in `n_balk`. Otherwise the customer is admitted: it produces an `arrive` event and joins the back of the queue.

**Service.** Service is non-preemptive: once a server starts a customer, it serves that customer to completion. A customer started at time s with service requirement T departs at time s + T. Both servers use the same service-time distribution (see Input models). A start produces a `start` event with the server number; a departure produces a `depart` event with the same server number.

**Server 1 start rule.** If Server 1 is idle and at least one customer is waiting, Server 1 immediately starts the customer at the front of the queue.

**Server 2 start rule.** Server 2 is an overflow agent. If Server 2 is idle and at least 3 customers are waiting in the queue (customers being served do not count), Server 2 immediately starts the customer at the front of the queue. Otherwise it does not start anyone. Once Server 2 starts a customer, it finishes that service.

**When the start rules are checked.** Both rules are checked at each of these moments: when a customer joins the queue, and when a server completes a service and becomes idle. At each such moment the Server 1 rule is checked first, then the Server 2 rule. Each rule starts at most one customer per check. Each check uses the number of customers waiting at the moment of the check, so a customer just started by Server 1 no longer counts as waiting when the Server 2 rule is checked.

**Order of processing at the same instant.** Events are processed in time order. Events at the same instant are processed in this order:
1. Service completions (departures), Server 1 before Server 2. Each departure frees its server, and then the start checks are made.
2. Arrivals, in their order in the arrival list. For each arrival, the admission decision (balk or admit) is made with the number in the system at that moment, after all departures at that instant. An admitted customer joins the back of the queue, and then the start checks are made.

Before the first event at `t_start` is processed, the start checks are made once. For a consistent input state this changes nothing.

**Balking rule.** At the instant of an arrival, the number in the system is the number of waiting customers plus the number of busy servers. The arrival balks if this number is 8, and is admitted otherwise.

**Customer ids.** Arrivals in the window are numbered in order of arrival, starting from 0, and balking arrivals take ids too. With fixed arrivals, the id of an arrival is its position in the whole-period arrival list. With simulated arrivals, the numbering starts at 0 at `t_start`. Customers already in the system at `t_start` take the ids given in `ids` in the input state. If `ids` is missing, they take −1, −2, … for the waiting customers (front first), −100 for the customer in Server 1 and −101 for the customer in Server 2.

**Starting state.** The simulation starts from the input state at `t_start`. Waiting customers are in the queue in the given order, front first. A customer in service at `t_start` departs at `t_start + (total − elapsed)`, where `total` is its service requirement (given, or drawn as described under Input models). Its arrival time is its `arr` value. A customer with `total − elapsed = 0` departs at `t_start`.

**Simulation window.** Every event at a time t with `t_start ≤ t < t_stop` is processed, in the order above. Events at `t_stop` or later are not processed. Arrivals before `t_start` are not processed: for fixed arrivals they are skipped, and they are already reflected in the input state.

**Outputs.**
- `y1`: the mean of (departure time − arrival time) over the customers who depart at times in `[t_start, t_stop)`, including customers who were in the system at `t_start`. `NaN` if no customer departs in the window.
- `y2`: the total time within `[t_start, t_stop)` during which Server 2 is serving a customer, divided by `t_stop − t_start`. A service that is in progress at `t_start` counts from `t_start`; one in progress at `t_stop` counts up to `t_stop`.
- `n_balk`: the number of `balk` events in the window.

**Recorded events and state.** When `record=True`, each processed event is recorded as `(time, event, customer, server)` in processing order, with times measured from the period start. The returned state at `t_stop` lists the waiting customers' arrival times in queue order, and for each server `None` or `{arr, elapsed, total}`, where `elapsed` is the time since the service started, measured up to `t_stop`, and `total` is the full service requirement. A customer whose departure is at `t_stop` or later is still in service at `t_stop`. Its `ids` are filled in as for the input state.

### Input models

There are two stochastic components, arrivals and service requirements. They are independent of each other.

**1. Arrivals: Poisson process with one constant rate per half-hour period.** For each period p = 0, …, 15, arrivals in that period form a homogeneous Poisson process with rate λ_p per minute, the same on every day. The interarrival times within a period are independent exponentials with mean 1/λ_p. Balking customers count as arrivals. Fit λ_p by maximum likelihood: the total number of arrivals in period p across all days in the data, divided by (30 × the number of days in the data). When arrivals are simulated for a window starting at `t_start` in period p, draw exponential gaps with rate λ_p starting at `t_start`, and keep arrivals before `t_stop`. Because the process is memoryless, nothing from before `t_start` is needed.

**2. Service requirements: lognormal, one distribution for all periods and both servers.** Each service requirement is T = exp(μ + σZ) with Z a standard normal draw. Fit μ and σ by maximum likelihood to all service requirements recorded in the data, pooled over all periods, days and servers: μ is the mean of ln(T), and σ is the standard deviation of ln(T) with divisor n. Do not vary these parameters by period, day or server. Draw T from `rng` when a customer starts service and no fixed service value is supplied.

**Remaining service of a customer in service at `t_start`.** If the input `total` is `None`, the customer's full requirement is unknown, so draw it from the lognormal conditioned on exceeding the elapsed time e. Let F(x) = Φ((ln x − μ)/σ) for x > 0, with F(0) = 0, where Φ is the standard normal distribution function. Draw V uniformly from [0, 1) with `rng`, set U = F(e) + (1 − F(e))·V, and set total = exp(μ + σΦ⁻¹(U)). If U ≥ 1 (numerical rounding), set total = e. The customer then departs at `t_start + (total − e)`, so `total − e` is never negative.

**Fixed service values.** When the `fixed['service']` list is given, the customers who start service at or after `t_start` take its values in order. When the list runs out, the remaining starts draw from the lognormal above. Customers already in service at `t_start` use their given `total` or the draw above.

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
