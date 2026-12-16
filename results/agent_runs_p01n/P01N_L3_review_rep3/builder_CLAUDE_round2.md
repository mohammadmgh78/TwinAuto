# Task: build a simulation model of a help desk

You are a simulation modeler. Build a discrete-event simulation model of the help desk described below, using the historical data in `data/`. Write the model in `sim/`.

## Rules

- Work **only inside this folder**: `C:\TwinAutoRuns\P01N_L3_review_rep3\builder`. Do not open, list, search or run anything outside it, for any reason. This includes the parent folder and any sibling folders.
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

**Entities and capacity.** The help desk has two servers, Server 1 and Server 2, and one first-come-first-served queue. A customer arrives, either balks or joins the queue, waits until a server takes it, is served by that server, and departs. The queue holds at most 6 waiting customers. A customer that is waiting is *in the queue*; a customer being served is *in service*. There is no limit on the number in service (at most 2, one per server).

**Arrivals and balking.** Arrivals occur at the times given by the arrival model under *Input models*. When a customer arrives at an instant at which 6 customers are already waiting in the queue, it balks: it leaves immediately, never enters the queue, does not return, and is counted in `n_balk`. A balking customer has a `balk` event and no `arrive` event. Otherwise the customer has an `arrive` event and joins the end of the queue. Customers in service do not count against the 6.

**Service.** Service is non-preemptive. A customer's service requirement is set when it starts service (from the fixed service list if one is given, otherwise drawn from the service model under *Input models*). A customer that starts service at time `s` on a server with requirement `S` departs at time `s + S`, and that server is then free. A customer in service is not interrupted and does not change server.

**Server 1 rule (R1).** If Server 1 is idle and the queue is not empty, Server 1 starts the customer at the front of the queue. R1 is checked whenever Server 1 becomes free and whenever a customer joins the queue.

**Server 2 rule (R2).** Server 2 starts the customer at the front of the queue only if Server 2 is idle and at least 3 customers are waiting at that moment. A customer that has just joined the queue counts as waiting. R2 is checked only (a) when Server 2 becomes free and (b) whenever a customer joins the queue. It is not checked at any other time. Once Server 2 has started a customer it serves that customer to completion.

**Order of processing.** Events are processed in time order. Events at the same instant `t` are processed in this order:

1. All departures at `t` are processed first, Server 1's before Server 2's. Each departure frees its server, and then the rule for that server is checked: R1 after Server 1 is freed, R2 after Server 2 is freed.
2. Then all arrivals at `t` are processed one at a time, in order of customer id. For each arrival: if 6 customers are waiting in the queue, it balks. Otherwise it joins the end of the queue, R1 is checked, and then R2 is checked.

The state given at `t_start` is used as it is. No server rule is applied to it before the first event is processed. Events at `t_start` are processed in the order above.

**Outputs over the window `[t_start, t_stop)`.** Only events with `t_start ≤ t < t_stop` are processed.

- `y1`: the mean time in the system (departure time minus arrival time) of the customers who depart in the window. A customer that was already in the system at `t_start` keeps its arrival time from the state, which is zero or negative relative to the period start. If no customer departs in the window, `y1` is NaN.
- `y2`: the total length of time within the window during which Server 2 holds a customer, divided by `t_stop − t_start`. A service on Server 2 that began before `t_start` counts from `t_start`. A service still in progress at `t_stop` counts up to `t_stop`.
- `n_balk`: the number of balk events in the window.

### Input models

1. **Arrival process.** Customers arrive as a Poisson process whose rate is constant within each half-hour period. The 16 rates `λ_p` (p = period 0 to 15, in customers per minute) may differ between periods. They do not depend on the day or on the state of the system. Family: Poisson process (exponential interarrival times) with a piecewise-constant rate. Fit: `λ_p` = (number of arrivals in period `p`, summed over all days in the data, including customers who balked) / (30 × number of days in the data). When arrivals are simulated for a period `p`, generate a Poisson process with rate `λ_p` on the minutes of that period that fall in `[t_start, t_stop)`.

2. **Service requirements.** Lognormal, with one pair of parameters `(M, σ)` for Server 1 and Server 2 together, the same in all periods and on all days. A service requirement is `S = exp(M + σ Z)` with `Z` a standard normal variable, so `ln S` is normal with mean `M` and standard deviation `σ`. Fit: `M` = mean of `ln(s)` and `σ` = standard deviation of `ln(s)` (dividing by the count, not by count − 1), over all service values `s` in the data, summed over all periods and days.

3. **Remaining service of a customer already in service at `t_start` when its `total` is `None`.** Let `F` be the lognormal cumulative distribution function with the fitted `(M, σ)`, and let `e` be the elapsed service at `t_start`. Draw `U` uniformly from the interval `(F(e), 1)` and set the full requirement `total = F⁻¹(U)`; the customer departs at `t_start + (total − e)`. The draw is conditional on the requirement exceeding `e`, because the customer is still in service. If `e = 0`, the draw is unconditional. When `total` is given, the remaining requirement is `total − elapsed` and no draw is made. A customer with remaining time 0 departs at `t_start`.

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
