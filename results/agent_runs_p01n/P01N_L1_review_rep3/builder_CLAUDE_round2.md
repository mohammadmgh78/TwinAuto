# Task: build a simulation model of a help desk

You are a simulation modeler. Build a discrete-event simulation model of the help desk described below, using the historical data in `data/`. Write the model in `sim/`.

## Rules

- Work **only inside this folder**: `C:\TwinAutoRuns\P01N_L1_review_rep3\builder`. Do not open, list, search or run anything outside it, for any reason. This includes the parent folder and any sibling folders.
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

**Entities and capacity.** Customers arrive at a help desk with two servers, Server 1 and Server 2, and one first-come-first-served queue. The system holds at most 8 customers, where the count is the number of customers waiting in the queue plus the number in service at Server 1 or Server 2. Each server serves one customer at a time.

**Periods.** A day has 16 periods of 30 minutes. Period `p` (0–15) covers minutes `[0, 30)` from its start. The arrival rate depends on the period (see *Input models*).

**Arrivals and balking.** When a customer arrives at time `t`:
- if the system holds fewer than 8 customers at that instant, the customer joins the back of the queue;
- if the system already holds 8 customers, the customer balks: it leaves at once, is counted in `n_balk`, never enters the queue or a server, and does not return.

**Service.** Service is non-preemptive: once a customer starts service, it keeps the server until its service requirement is complete, and then it departs. The service requirement of a customer is drawn when the customer starts service. Both servers use the same service distribution.

**Server 1 rule.** Whenever Server 1 is idle and at least one customer is waiting, Server 1 takes the customer at the front of the queue and starts serving that customer.

**Server 2 rule (overflow).** Whenever Server 2 is idle and at least 3 customers are waiting in the queue at that moment, Server 2 takes the customer at the front of the queue and starts serving that customer. Otherwise Server 2 stays idle. A customer waiting in the queue is not counted as "in service", and a customer already in service is not counted as "waiting". Once Server 2 starts a customer, it finishes that service even if the queue later drops below 3.

**When the dispatch rules are checked.** The Server 1 rule and then the Server 2 rule are applied after every event (a departure or an arrival) has been processed. The Server 1 rule is therefore always applied before the Server 2 rule, so the queue length the Server 2 rule sees is the number of waiting customers after any customer Server 1 has just taken.

**Order of processing at the same instant.** Events are processed one at a time in order of time. At the same time `t`:
1. departures are processed before arrivals;
2. if several departures occur at `t`, Server 1's departure is processed before Server 2's;
3. if several arrivals occur at `t`, they are processed in arrival order;
4. after each event, the dispatch rules above are applied before the next event is processed.

**Initial state.** At `t_start` the given state is taken as it is, and any events at `t_start` are then processed in the order above. If the given state has an idle server that the dispatch rules would fill (Server 1 idle with waiting customers, or Server 2 idle with at least 3 waiting), apply the dispatch rules once before processing the events at `t_start`. A customer in service at `t_start` continues its service: its service requirement is `total` if given, otherwise it is drawn as described under *Input models*. A customer whose `total − elapsed` is 0 departs at `t_start`.

**Outputs over the window `[t_start, t_stop)`.** Only events at times `t` with `t_start ≤ t < t_stop` are processed.
- `y1`: the mean of (departure time − arrival time) over the customers who depart at a time in the window, where arrival time is the customer's original arrival time (for a customer already in the system at `t_start`, its arrival time in the given state). If no customer departs in the window, `y1` is NaN.
- `y2`: the total time within the window during which Server 2 is serving a customer, divided by `t_stop − t_start`. A customer in service at `t_start` counts from `t_start`; a service still in progress at `t_stop` counts up to `t_stop`.
- `n_balk`: the number of balk events in the window.

### Input models

- **Arrival process.** Arrivals form a nonhomogeneous Poisson process that is piecewise constant over the 16 periods: during period `p`, arrivals (including those that later balk) form a homogeneous Poisson process with rate `λ_p` per minute on `[0, 30)`. The 16 rates are separate parameters, one per period index, and there is no other variation (no day-to-day or random rate effect). Fit each `λ_p` by maximum likelihood: the total number of arrivals in period `p` over all days in the data, divided by (30 minutes × the number of days in the data). When arrivals are simulated for a part of a period, generate the Poisson arrivals on `[t_start, 30)` only; because a Poisson process has no memory, no arrivals before `t_start` need to be generated.

- **Service requirements.** Each service requirement `S` is lognormally distributed: `ln S ~ Normal(μ, σ²)`, with `S > 0`, the same distribution for both servers, and independent across customers and of the arrival process. The parameters `μ` and `σ` are constant (they do not vary by period or by server). Fit them by maximum likelihood to the service requirements of all customers in the `service` field of the history lines, counting each customer once (the mean and standard deviation of the natural logarithm of these values give the maximum-likelihood estimates).

- **Remaining service of a customer already in service.** When the given `total` is `None` for a customer in service at `t_start`, with service already received `elapsed = e`, its full requirement is drawn from the lognormal distribution conditioned on exceeding `e` (that is, `S | S > e`, for example by inverse-CDF sampling from the upper tail beyond `e`). The remaining service is `S − e`. Draw this once, at `t_start`, and keep it for that customer. If `e = 0`, this is an ordinary lognormal draw.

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
