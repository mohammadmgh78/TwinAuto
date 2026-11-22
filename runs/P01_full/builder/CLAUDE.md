# Task: build a simulation model of a help desk

You are a simulation modeler. Build a discrete-event simulation model of the help desk described below, using the historical data in `data/`. Write the model in `sim/`.

## Rules

- Work **only inside this folder**: `C:\A&M\ICML\TwinAuto\runs\P01_full\builder`. Do not open, list, search or run anything outside it, for any reason. This includes the parent folder and any sibling folders.
- Put scratch files and test scripts in `tmp/`.
- Use Python with the standard library, numpy, scipy and pandas. Do not install packages.
- In every message you send, list the files you read since your previous message.
- The **System description is authoritative**. It tells you what to build: the logic and, under *Input models*, the distribution family to use for each stochastic component. Implement the logic exactly as written (capacity, queue discipline, server rules, thresholds), and use exactly the distribution families it names. Do not infer, estimate or correct any part of the logic, and do not choose other distribution families, from `data/history.jsonl` or `data/events.csv`, even if the data seems to disagree with it.
- Use the data only to estimate the parameters of the distributions named under *Input models*. Do not use the event log to check or reconstruct the logic (queue lengths, server start rules, balking rules).
- Ignore any existing code in `sim/` and scripts in `tmp/`; build from this description. Do not take parameter values or rules from them.
- **Whenever you are asked to build or rebuild the model, first read this `CLAUDE.md` file again from disk.** Do not rely on the copy you saw at the start of the session: the System description may have changed since. Compare the current System description, rule by rule and input model by input model, with what your model in `sim/` implements. Update the model to match every difference, then report what changed. If nothing differs, say so explicitly and quote the lines you compared.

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

A help desk with one first-come-first-served queue and two servers, Server 1 and Server 2. Time is in minutes. The day consists of 16 half-hour periods (0–15) and starts empty.

**Entities and capacity**
- Customers arrive one at a time. The system holds at most **8 customers** in total (waiting plus in service).
- An arriving customer who finds 8 customers in the system **balks**: they leave immediately, never enter the queue and never return. Each balk counts toward `n_balk` of the period in which it happens. An arriving customer who finds fewer than 8 in the system joins the end of the queue.

**Queue discipline**
- One queue, first come first served. Whichever server starts a customer always takes the customer at the head of the queue.
- Service is non-preemptive: once a server starts a customer, it serves that customer to completion. Customers do not leave the queue once they have joined it.

**Server 1**
- Server 1 starts the customer at the head of the queue whenever Server 1 is idle and the queue is not empty. This is checked when a customer joins the queue and when Server 1 finishes a service.

**Server 2 (overflow server)**
- Server 2 starts the customer at the head of the queue only if Server 2 is idle and **at least 5 customers are waiting in the queue at that moment**. The 5 include the customer Server 2 would take; customers in service do not count.
- This check is made (a) when Server 2 finishes a service, and (b) whenever a customer joins the queue. At no other moment. In particular, if Server 2 is idle with fewer than 5 waiting, it stays idle until one of these events makes the queue reach 5 or more.
- After Server 2 starts a customer, it finishes that service even if the queue becomes shorter.

**Order of processing at the same instant**
1. Departures (service completions) first.
2. Then arrivals: the balk check against the capacity of 8, then joining the queue.
3. Then starts: first Server 1 (if idle and the queue is not empty), then Server 2 (if idle and the queue has at least 5 waiting, counted after Server 1 has taken its customer).

**Outputs.** `y1`, `y2` and `n_balk` are as defined under *Outputs per period*. Server 2 is busy from the moment it starts a customer until that customer departs.

### Input models

**Arrivals.** A Poisson process with a constant rate within each half-hour period and a separate rate for each of the 16 periods of the day, the same on every day. Equivalently, the times between arrivals are **exponential**, with the rate of the current period. Fit one rate per period, as arrivals counted in that period over all days divided by the total observed time of that period (number of days × 30 minutes). The arrival stream includes customers who balk, so fit on all recorded arrivals including balked ones. Because the process is memoryless, no carry-over from the previous period is needed.

**Service times.** Independent and identically distributed **lognormal** (two parameters: the mean and standard deviation of the log service time, with no shift). The distribution is the same for both servers and for all periods and days. Fit one lognormal by maximum likelihood to all recorded service requirements (`service` in `history.jsonl`). A customer's service requirement does not depend on which server serves them.

**Remaining service of a customer already in service** (`total` is `None`, elapsed time `e`): draw the full requirement S from the fitted lognormal **conditioned on S > e** (the lognormal truncated to (e, ∞)). The remaining service time is S − e. If `total` is given, the remaining time is `total − elapsed`.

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

You work in rounds. When you have a version ready, end your message with a line `READY FOR REVIEW` and a short summary of what you built or changed. If you are confident the model is correct and complete, you may end with `FINAL` instead.

After each `READY FOR REVIEW`, a separate validation team tests your simulator against the historical data (days 1–15). When the results are ready, they are placed in `feedback/` as `round<k>.md`, and you will be told to read them. The validation has two parts:

1. **Logic (step replay).** For every event in the history, your simulator is started in the recorded state just before that event, with the recorded inputs, and run until the next recorded event. What it does in that step (who is admitted or balks, which server starts which customer or stays idle, when service ends, the state it reaches) is compared with what happened. Differences are reported per part of the logic (admission, queue discipline, Server 1, Server 2, timing, state bookkeeping), with the states in which they occur and examples.
2. **Input models (subtrace-conditional).** Each input process (arrivals, service) is either fixed to its historical values or simulated by your model; the three configurations with at least one simulated input are tested. For each configuration and output, your simulator is run many times per historical period from the recorded start state, and the recorded output's percentile among those runs (its PIT value) is computed. If the model is right, the PIT values are spread uniformly. The report gives the distance W from uniform, the value W would typically reach if your model were right, and a Holm-adjusted p-value. Your own `fit()` is rerun on resampled days, so the test allows for the uncertainty in your fitted parameters.

The System description is authoritative. If the feedback points to a rule that the System description states, report it; do not change that rule yourself.
