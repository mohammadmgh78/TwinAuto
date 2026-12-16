# Task: build a simulation model of a help desk

You are a simulation modeler. Build a discrete-event simulation model of the help desk described below, using the historical data in `data/`. Write the model in `sim/`.

## Rules

- Work **only inside this folder**: `C:\TwinAutoRuns\P01S_L2_replay_rep2\builder`. Do not open, list, search or run anything outside it, for any reason. This includes the parent folder and any sibling folders.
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

The help desk has two servers, Server 1 and Server 2, and one queue. Time is in minutes. A simulation period is 30 minutes long, with time 0 at the start of the period.

**Capacity.** At most 8 customers can be in the system at any time. The number in system N is the number of customers waiting in the queue plus the number in service on Server 1 and Server 2.

**Arrivals and balking.** When a customer arrives:
1. If N = 8, the customer balks. It leaves at once, never joins the queue and is never served. It is counted in n_balk. N does not change.
2. Otherwise the customer is admitted, and N increases by 1:
   a. If Server 1 is idle, the customer starts service on Server 1 immediately (see Starting service).
   b. Otherwise (Server 1 is busy) the customer joins the tail of the queue. Then, if Server 2 is idle, the Server 2 check is made.

**Queue.** The queue is ordered by joining time: the head is the customer who has waited longest and the tail is the customer who joined most recently. A customer leaves the queue only by starting service on a server.

**Server 1.** Server 1 takes the customer who has waited longest. Server 1 is checked when it becomes idle (after its own departure) and at arrival step 2a. If Server 1 is idle and the queue is not empty at a check, Server 1 starts the customer at the head of the queue.

**Server 2.** Server 2 is an overflow server. It starts a customer only if at least 5 customers are waiting in the queue at that moment (customers in service are not counted). The Server 2 check is made:
- when Server 2 becomes idle (after its own departure), and
- when a customer joins the queue (arrival step 2b), if Server 2 is idle.

At a check, if Server 2 is idle and the queue holds at least 5 customers, Server 2 starts the customer at the tail of the queue, that is the customer who joined most recently; this may be the customer who has just joined. That customer leaves the queue. Otherwise Server 2 stays idle. Server 2 never takes the customer at the head of the queue, and no other rule makes Server 2 start a customer.

**Starting service.** When a customer starts service on a server at time t, its service requirement S is drawn as described under Input models. The customer departs at t + S. A server holds at most one customer. Service is non-preemptive: a customer in service keeps its server until it departs, whatever happens in the queue.

**Departures.** When a customer departs at time t, N decreases by 1, its time in system is t minus its arrival time, and its server becomes idle and makes its check (Server 1 or Server 2 as above).

**Order of events at the same instant.** Events at the same time are processed in this order, and each event (with the checks it triggers) is completed before the next one is processed:
1. departures, Server 1 before Server 2;
2. arrivals, in order of arrival.

**Simulation window.** A run starts from a given state at time t_start, the state just before any event at t_start is processed, and processes every event at a time t with t_start ≤ t < t_stop. Events at t_stop and later are not processed. Customers in the state at t_start keep their original arrival times.

**Outputs over the window [t_start, t_stop)**, with L = t_stop − t_start:
- `y1`: the mean time in system (departure time minus arrival time, including any time before t_start) of the customers who depart in the window; NaN if no customer departs in the window.
- `y2`: the total time in the window during which Server 2 is serving a customer, divided by L.
- `n_balk`: the number of customers who balk in the window.

### Input models

**1. Arrivals.**
- Family: Poisson process with a piecewise-constant rate. Within period p (p = 0, ..., 15) arrivals form a homogeneous Poisson process with rate λ_p customers per minute. Arrivals do not depend on the system state, on service times or on other periods. Balked customers are arrivals.
- Parameters: one rate per period, λ_0 to λ_15. Fit each λ_p by maximum likelihood (arrival count in period p divided by the total exposure of period p, pooled over all days in the data).
- Simulation: when arrivals are simulated, the next arrival after time t is at t + X, where X is exponential with rate λ_p for the period p of the simulation. Repeat from each arrival. Because the simulator runs within one period, no period boundary is crossed; arrivals at or after t_stop are not processed.

**2. Service requirements.**
- Family: lognormal. The service requirement S (minutes) is such that ln S is normal with mean μ and standard deviation σ > 0.
- The same distribution applies to Server 1 and Server 2, to all periods and days, and to every queue state. S does not depend on the other customers or on the arrivals.
- Parameters: one pair (μ, σ) for the whole data. Fit by maximum likelihood to all service requirements in the data, pooled over all periods.
- Simulation of a customer starting service: draw a fresh S from this lognormal distribution.
- Remaining service of a customer already in service at t_start, when its total requirement is not given: let e be the service already received (elapsed), F the lognormal distribution function with parameters μ and σ, U a uniform draw on (0, 1). Set S = F⁻¹(F(e) + U·(1 − F(e))) and the remaining service R = S − e. This is a lognormal draw conditioned on S > e; for e = 0 it is an ordinary lognormal draw.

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
