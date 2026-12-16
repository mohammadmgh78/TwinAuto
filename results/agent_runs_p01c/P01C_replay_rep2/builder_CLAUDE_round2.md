# Task: build a simulation model of a help desk

You are a simulation modeler. Build a discrete-event simulation model of the help desk described below, using the historical data in `data/`. Write the model in `sim/`.

## Rules

- Work **only inside this folder**: `C:\TwinAutoRuns\P01C_replay_rep2\builder`. Do not open, list, search or run anything outside it, for any reason. This includes the parent folder and any sibling folders.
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

A help desk with two agents (Server 1 and Server 2) and one shared waiting line. Time is in minutes. A day has 16 periods of 30 minutes (period 0–15) and starts empty.

**Entities and capacity**
- Customers arrive one at a time. The number in system is the number waiting plus the number being served (0, 1 or 2).
- Capacity is 8 customers in system.

**Admission (balking)**
- When a customer arrives, count the customers in system just before the arrival (waiting plus in service). If this count is 8, the customer balks: they leave at once, never return, are counted in `n_balk`, and do not enter the system (they are recorded with a `balk` event only, no `arrive` event).
- Otherwise (count 0–7) the customer is admitted (`arrive` event) and joins the end of the waiting line; the start rules below are then checked.

**Queue discipline**
- One first-come-first-served line. Whichever server starts a customer always takes the customer at the front of the line (earliest arrival).

**Server 1 start rule**
- Server 1 starts the front customer whenever Server 1 is idle and the line is not empty. No other condition.
- It is checked when a customer joins the line and when Server 1 becomes free.

**Server 2 start rule (overflow agent)**
- Server 2 starts the front customer only if Server 2 is idle and at least 3 customers are waiting in the line at that moment (the count of waiting customers, not counting anyone in service, and including a customer who has just joined).
- It is checked only (a) when Server 2 becomes free, and (b) whenever a customer joins the line — in both cases after Server 1's rule has been applied.
- If fewer than 3 are waiting (0, 1 or 2), Server 2 stays idle, even if customers are waiting.

**Service**
- Service is non-preemptive: once started, a customer is served to completion by the same server, then departs (`depart` event). Service requirements have the same distribution for both servers.

**Order of processing**
- After every event, apply the start rules in this order: first Server 1's rule, then Server 2's rule. Each started customer is removed from the front of the line at that moment, so Server 2's check uses the number waiting after Server 1 has taken its customer.
- Thus when an admitted customer arrives and Server 1 is idle, Server 1 takes them immediately (the line was empty); Server 2 never takes a customer while Server 1 is idle.
- Events at the same instant: first all departures (Server 1's before Server 2's), each followed by the start-rule checks; then arrivals in order of arrival time, each followed by the admission decision and the start-rule checks.
- A customer who starts service at their arrival instant has a waiting time of 0.

**Outputs per period (or window [t_start, t_stop))**
- `y1`: mean time in system (departure time minus arrival time, in minutes, including waiting and service) of the customers who depart in the window; NaN if none depart. Customers who arrived in an earlier period count in the period in which they depart. Balked customers are not included.
- `y2`: fraction of the window during which Server 2 is serving a customer.
- `n_balk`: number of arrivals in the window that balked.

### Input models

**Arrivals**
- Non-homogeneous Poisson process with a rate that is constant within each half-hour period and differs between periods: 16 rates, one per period of the day (0–15), the same for every day.
- Fit each period's rate by maximum likelihood: the total number of recorded arrivals in that period over all days (balked customers included, they are arrivals) divided by the total observed time (number of days × 30 minutes).
- To simulate a period (or the part [t_start, t_stop) of it): exponential inter-arrival times with that period's rate, starting from t_start; equivalently a Poisson number of arrivals placed uniformly over the window.
- Arrivals and balking are separate: the arrival process includes customers who later balk.

**Service times**
- Independent and identically distributed for every customer, both servers, every period and every day, independent of the arrival process: **lognormal** distribution (two parameters, no shift).
- Fit by maximum likelihood (mean and standard deviation of the log of the service requirements) on all recorded service requirements in `history.jsonl` (the `service` lists; each customer appears once, in the period in which they started).
- Customer already in service when the simulation starts, with `total` not given: draw the remaining service time from the lognormal conditioned on the service requirement exceeding the elapsed time `e`: draw S from the fitted lognormal restricted to S > e (for example by inverse CDF: U uniform on (F(e), 1), S = F⁻¹(U)), and the remaining time is S − e. If `total` is given, the remaining time is `total − elapsed`.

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
