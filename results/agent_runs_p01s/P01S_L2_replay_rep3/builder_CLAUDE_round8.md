# Task: build a simulation model of a help desk

You are a simulation modeler. Build a discrete-event simulation model of the help desk described below, using the historical data in `data/`. Write the model in `sim/`.

## Rules

- Work **only inside this folder**: `C:\TwinAutoRuns\P01S_L2_replay_rep3\builder`. Do not open, list, search or run anything outside it, for any reason. This includes the parent folder and any sibling folders.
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

### Entities and capacity

- Customers arrive at a help desk with two servers, Server 1 and Server 2, and one queue.
- The system holds at most **8 customers** in total: the customers waiting in the queue plus the customers in service on Server 1 or Server 2. The limit of 8 is shared, not per server.
- Each customer is served once, by one server. Service is non-preemptive: once a customer starts service, it keeps the server until its service requirement is completed.
- Both servers draw service requirements from the same distribution (see *Input models*).

### Arrivals and balking

- At each arrival time one customer arrives. If at that instant 8 customers are in the system (queue plus both servers), the customer **balks**: it leaves at once, never returns, is counted in `n_balk` and produces a `balk` event. It never enters the queue.
- Otherwise the customer joins the **tail** of the queue at that instant. Then the start rules below are applied.
- Balked customers are part of the arrival process (they count as arrivals) but not of the queue or the system.

### Queue discipline and start rules

- **Server 1** starts a customer whenever it is idle and the queue is not empty. It takes the customer at the **head** of the queue, the one who has waited longest. The start happens at the same instant.
- **Server 2** (overflow agent) starts a customer only when **at least 3 customers are waiting** in the queue at that moment. The queue count includes a customer who has just joined the queue. Server 2 checks this rule only at these two moments:
  - when Server 2 becomes free (a service on Server 2 ends at that instant), and
  - when a customer joins the queue (an arrival that is not balked).
- When Server 2 starts a customer, it takes the customer at the **head** of the queue, the one who has waited longest, exactly as Server 1 does. It is not necessarily the customer who has just joined: if an arrival brings the queue to 3 while Server 2 is idle, the head of the queue starts on Server 2 at once.
- Server 2 does not check the rule at any other time. In particular, a customer leaving the queue because Server 1 started it does not trigger a check by Server 2.
- A server that is idle and does not start a customer stays idle until the next event that triggers a check for it.

### Order of processing at the same instant

- Process events in time order. At one instant `t`, first process all service completions at `t` (a customer whose service ends at `t` leaves and frees its server), then all arrivals at `t`.
- After each service completion at `t`: apply Server 1's start rule (if Server 1 is now idle and the queue is not empty, it starts the head). Server 2 is not checked by this completion unless the completion was on Server 2 itself, in which case Server 2's check applies.
- After each arrival at `t` that joins the queue: apply Server 1's start rule first, then Server 2's check (if Server 2 is idle).
- Both servers are checked in the order Server 1, then Server 2, when both are candidates at the same instant.
- A customer that starts service at `t` with service requirement `s` finishes at `t + s`.

### Outputs

Times are measured from the period start, and every output is computed over the window `[t_start, t_stop)` that the simulator is asked to run:

- `y1`: mean time in system, that is departure time minus arrival time, of the customers who **depart** (finish service) in the window. Customers already in the queue or in service at `t_start` count with their original arrival time. If no customer departs in the window, `y1` is NaN.
- `y2`: the fraction of the window during which **Server 2 is busy serving** a customer (time from a start on Server 2 to the matching departure, clipped to the window). A customer in service on Server 2 at `t_start` counts from `t_start`.
- `n_balk`: the number of arrivals in the window that balk.

### Input models

- **Arrivals.** The arrival process is a non-homogeneous Poisson process with a **piecewise-constant rate** over the day. There are 16 half-hour periods (periods 0 to 15), and the rate is constant within each period. Fit one rate `λ_p` for each period `p` by maximum likelihood, using the recorded arrival times (balked arrivals included). Interarrival times within period `p` are exponential with rate `λ_p`. To simulate arrivals from `t_start`, draw exponential interarrival times with rate `λ_p` starting at `t_start` and stop at `t_stop`. Because of the memoryless property, no arrival state needs to be kept beyond the last arrival time.

- **Service requirements.** Every service requirement, for either server, is drawn from a **lognormal** distribution: `ln(s) ~ Normal(μ, σ)`. Fit one pair `(μ, σ)` by maximum likelihood to all recorded service requirements, pooled over all periods and both servers. The distribution does not vary with the period. A service requirement is drawn when the customer starts service.

- **Residual service of a customer already in service at `t_start`.** When the total service requirement is not given (the `total` field of the state is `None`), the remaining service time of a customer whose elapsed service is `e` must be drawn from the lognormal distribution **conditioned on exceeding `e`**. Draw `u` uniformly from the interval `[F(e), 1)`, where `F` is the cumulative distribution function of the fitted lognormal, and set the total requirement to `F⁻¹(u)`. The remaining time is then `F⁻¹(u) − e`. This is the same law as the service requirement, so it does not depend on the period.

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
