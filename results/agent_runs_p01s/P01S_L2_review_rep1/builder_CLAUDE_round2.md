# Task: build a simulation model of a help desk

You are a simulation modeler. Build a discrete-event simulation model of the help desk described below, using the historical data in `data/`. Write the model in `sim/`.

## Rules

- Work **only inside this folder**: `C:\TwinAutoRuns\P01S_L2_review_rep1\builder`. Do not open, list, search or run anything outside it, for any reason. This includes the parent folder and any sibling folders.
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

Time is in minutes from the start of the period. Each period is 30 minutes long (period index 0–15). Every simulated period is a 30-minute window; a day starts with an empty system.

**Entities and capacity**

- The help desk has two servers, Server 1 and Server 2, and one waiting queue.
- The system holds at most **8 customers**: the customers waiting in the queue plus the customers in service. The number in system is the queue length plus the number of busy servers.
- Each server serves at most one customer at a time.

**Arrivals and balking**

- Customers arrive at the times given by the arrival input model below. Each arrival is processed in time order.
- When a customer arrives, if the number in system is already 8 (counted just before the arrival), the customer **balks**: it leaves immediately, it is recorded as a balk, it does not enter the queue and it does not return. A balk is recorded in `n_balk` and as a `balk` event.
- Otherwise the customer **joins the end of the queue** and is recorded as an `arrive` event.
- Balking has no effect on the arrival process: balked customers are still arrivals.

**Service**

- Service is **non-preemptive**. A customer's service requirement is drawn when the customer starts service (see Input models). The customer departs when its service has lasted its full requirement, and a server is free again at that instant.
- Both servers draw service requirements from the same distribution.

**Server 1 (main agent)**

- Server 1 starts a customer whenever it is free and the queue is not empty. It takes the customer who has waited longest, i.e. the **head** of the queue (first in, first out).
- Server 1 has no threshold.

**Server 2 (overflow agent)**

- Server 2 starts a customer only if it is free **and at least 3 customers are waiting in the queue** at that moment. Customers in service do not count as waiting. A customer who has just joined the queue counts.
- This check is made at exactly two moments, and at no other time: (a) when Server 2 becomes free, i.e. when a service on Server 2 ends; (b) whenever a customer joins the queue.
- When the check succeeds, Server 2 takes the customer who has waited longest, i.e. the **head** of the queue (first in, first out), the same as Server 1. The queue then has one customer fewer.
- If the check fails, Server 2 stays idle. A later departure from Server 1 does not make Server 2 check the queue.
- Once Server 2 starts a customer, it serves that customer to completion (non-preemptive).

**Order of processing**

- Events are processed in increasing time. Events at the same time are processed in this order:
  1. departures, Server 1 before Server 2;
  2. arrivals, in increasing customer id.
- After each processed event, the start rules are applied in this order: first the Server 1 rule; then, if the event was a departure from Server 2 or a customer joining the queue, the Server 2 rule. The Server 2 rule uses the queue length after the Server 1 rule has been applied.
- The state given at `t_start` is used as it is. A customer whose full requirement equals its elapsed service departs at `t_start` as a departure event, before any arrival at `t_start`.
- A customer started at time `t` (by either server) has its departure at `t` plus its service requirement.

**Outputs (over the window [t_start, t_stop))**

- `y1`: the mean time in system, departure time minus arrival time, of the customers who **depart** in the window. For a customer already in the system at `t_start`, its arrival time is the value stored in the state (it may be negative, since times are relative to the period start). `y1` is NaN if no customer departs in the window.
- `y2`: the total time within the window during which Server 2 is serving a customer (from its start to its departure, clipped to the window), divided by `t_stop − t_start`.
- `n_balk`: the number of balk events in the window.

### Input models

- **Arrivals.** For each period `p` (0–15) the arrivals form a **homogeneous Poisson process** with its own rate `λ_p` (customers per minute). Each period has a separate rate. The rate does not depend on the day, and the process is independent of the system state. Within a period the process is simulated as exponential inter-arrival times with rate `λ_p`, starting from the first time at or after `t_start` and ending at the window end. Because the process is memoryless, a simulation that starts mid-period needs no special handling of the time already elapsed. Fit each `λ_p` by maximum likelihood: the number of arrivals in period `p` divided by the total observed time in period `p` (30 minutes per day, over all days).
- **Service requirements.** Each service requirement is an independent draw from a **lognormal distribution with location 0**, i.e. `log(S) ~ Normal(μ, σ²)`, with two parameters `μ` and `σ`. The distribution is the same for every period, for both servers and for all customers. Fit `μ` and `σ` by maximum likelihood to the recorded service requirements (the `service` field of the history, pooled over all periods and days). Draw requirements of customers who start service in the simulation from this distribution, unless the `fixed` service list supplies them.
- **Remaining service of a customer already in service at `t_start`.** When the state gives `total` as `None`, do not draw a fresh requirement. The full requirement `T` must be drawn from the lognormal distribution **conditioned on `T > e`**, where `e` is the elapsed service in the state. Use the inverse-CDF method: draw `u` uniformly on `(F(e), 1)`, where `F` is the lognormal CDF, and set `T = F⁻¹(u)`. The remaining service is `T − e`. If `e = 0`, this is the unconditional distribution. Use the `rng` for all draws.
- A customer in service whose `total` is given uses that `total` as its full requirement, with no new draw.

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
