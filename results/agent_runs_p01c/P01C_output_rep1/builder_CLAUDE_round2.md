# Task: build a simulation model of a help desk

You are a simulation modeler. Build a discrete-event simulation model of the help desk described below, using the historical data in `data/`. Write the model in `sim/`.

## Rules

- Work **only inside this folder**: `C:\TwinAutoRuns\P01C_output_rep1\builder`. Do not open, list, search or run anything outside it, for any reason. This includes the parent folder and any sibling folders.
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

### Entities and resources

- Customers arrive one at a time. There are two servers, Server 1 and Server 2, and one waiting line (the queue).
- **Capacity:** at most 8 customers may be in the system: the customers waiting in the queue plus the customers in service (0, 1 or 2).
- **Queue discipline:** first come, first served. Whichever server starts a customer always takes the customer at the front of the queue (the earliest arrival still waiting).
- Service is non-preemptive: once a server starts a customer, it serves that customer until the service requirement is complete, then the customer departs. Each customer is served by exactly one server.

### Rules

1. **Admission (balking).** When a customer arrives, count the customers in the system (queue plus in service) just before the arrival. If the count is 8, the customer balks: it leaves at once, never joins the queue, never returns, and has no service. Otherwise (count 0–7) the customer joins the back of the queue and is "admitted".
2. **Server 1.** Server 1 starts work whenever it is idle and the queue is not empty. It is checked:
   - when a customer joins the queue (right after the join);
   - when Server 1 finishes a service (right after the departure).
   If Server 1 is idle and the queue is not empty at a check, it starts the front customer at once (so an arriving customer who finds Server 1 idle and nobody waiting starts service with Server 1 at its arrival time and has zero wait).
3. **Server 2 (overflow).** Server 2 starts a customer only if it is idle and **at least 4 customers are waiting in the queue** at that moment (customers in service are not counted). It is checked only at these moments:
   - when a customer joins the queue, after the Server 1 check of rule 2 (so the customer who just joined counts as waiting if Server 1 did not take anyone);
   - when Server 2 finishes a service (right after the departure).
   If the condition holds at a check, Server 2 starts the front customer of the queue at once. Server 2 starts at most one customer per check. Server 2 is not checked at Server 1's departures or at any other moment; when the queue has fewer than 4 waiting, Server 2 stays idle even though customers are waiting.
4. **Order of processing at the same instant.** If several events occur at the same time, process all departures first (Server 1's before Server 2's, each followed by that server's own check), then arrivals in order of arrival, each one fully (admission, join, Server 1 check, Server 2 check) before the next. A customer in service whose remaining service is 0 at the start of a simulated window departs at that start time, before anything else.

### Outputs per period (computed over the simulated window [t_start, t_stop), by default the 30-minute period)

- `y1`: mean time in system (departure time minus arrival time, in minutes) over the customers who **depart** within the window, including customers who arrived in an earlier period. Balked customers are not included. NaN if no customer departs in the window.
- `y2`: the total time within the window during which Server 2 is serving a customer, divided by the window length.
- `n_balk`: the number of arriving customers who balked within the window.

### Input models

- **Arrivals:** a Poisson process whose rate is constant within each half-hour period and differs between periods: one rate per period of the day (16 rates, period 0–15), the same for every day. Interarrival times within a period are exponential with that period's rate; when simulating a window, generate arrivals from t_start with the current period's rate. Estimate each period's rate from all recorded arrivals in that period across days (the recorded arrivals include customers who balked, so the rate is the rate of all arrivals before admission).
- **Service times:** independent and identically distributed for every customer, for both servers and for every period, from a **lognormal distribution** (two parameters, no shift/location parameter). Fit one lognormal to all recorded service requirements pooled across servers, periods and days. A customer's service requirement is drawn when it starts service and does not depend on which server serves it.
- **Remaining service of a customer already in service** (state with `total` = None and elapsed e): draw the full requirement S from the fitted lognormal conditioned on S > e (for example by inverse-CDF sampling on the interval (F(e), 1)), and the remaining time is S − e.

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
