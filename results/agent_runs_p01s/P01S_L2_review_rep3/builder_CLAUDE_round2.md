# Task: build a simulation model of a help desk

You are a simulation modeler. Build a discrete-event simulation model of the help desk described below, using the historical data in `data/`. Write the model in `sim/`.

## Rules

- Work **only inside this folder**: `C:\TwinAutoRuns\P01S_L2_review_rep3\builder`. Do not open, list, search or run anything outside it, for any reason. This includes the parent folder and any sibling folders.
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

The help desk has two servers, Server 1 and Server 2, and one queue. Time is in minutes. Each day starts with both servers idle and the queue empty; the state carries from one period to the next as it is at the end of the previous period.

### Logic

**Capacity.** At most 8 customers may be in the system at any time. The number in the system is the number of waiting customers plus the number being served.

**Arrivals and balking.** When a customer arrives at time t, look at the number in the system just before t. If it is 8, the customer balks: it leaves at once, it is counted as a balk, and it never returns. Otherwise the customer joins the back of the queue at time t, and the dispatch rules below are applied.

**Service.** Service is non-preemptive. Once a server starts a customer, it serves that customer to completion; no event interrupts it. A customer's time in system is the time from its arrival to the instant its service completes (its departure).

**Server 1.** Whenever Server 1 is idle and the queue is not empty, Server 1 takes the waiting customer at the front of the queue, the one that has waited longest, and starts serving it at once.

**Server 2.** Server 2 is an overflow server. It starts a customer only if at least 3 customers are waiting in the queue at the moment of the check. The check is made in two cases: (a) when Server 2 becomes free, that is, when its service completes; (b) when a customer joins the queue (after Server 1's dispatch rule has been applied for that arrival, see the order below). At a check, if Server 2 is idle and at least 3 customers are waiting, Server 2 takes the waiting customer at the front of the queue, the one that has waited longest, and starts serving it at once. Server 2 thus takes customers in the same order as Server 1. Otherwise Server 2 stays idle until its next check. Waiting customers are counted only in the queue; customers being served are not counted.

**Processing order.** Events are processed in time order. When several events have the same time, process them in this order:
1. Service completions, first for Server 1 then for Server 2. Each completion removes its customer from the system and is followed by the dispatch rule of that server (Server 1 rule, or Server 2 check).
2. Arrivals, in order of arrival. Each arrival is either balked or joins the queue, and is followed by the dispatch rule: first the Server 1 rule (if Server 1 is idle, it takes the front of the queue), then the Server 2 check.

**Outputs.** Each output is computed over the window [t_start, t_stop) of the period being simulated.
- `y1`: the mean time in system (departure time minus arrival time) of the customers whose service completes in the window. It is undefined (NaN) if no customer departs in the window.
- `y2`: the fraction of the window during which Server 2 is serving a customer. A service counts as busy from the instant it starts to the instant it completes; only the part inside the window is counted. The denominator is t_stop minus t_start.
- `n_balk`: the number of arrivals in the window that balk.

### Input models

**Arrivals.** The arrival process is a Poisson process whose rate depends only on the half-hour period of the day. Let λ_p be the arrival rate, in customers per minute, for period p (p = 0 to 15). Within period p, arrivals are a homogeneous Poisson process with rate λ_p, so inter-arrival times are exponential with mean 1/λ_p. The arrival process does not depend on the state of the system: it includes the customers who will balk, and it is not affected by balking or by any server. Estimate each λ_p separately by maximum likelihood from all arrivals of period p across the days in the data: the number of arrivals in period p divided by the total observed time of period p (30 minutes times the number of days). When arrivals are simulated from t_start inside period p, the first arrival after t_start is at t_start plus an exponential time with rate λ_p, and later arrivals follow with the same rate.

**Service requirements.** Every customer's service requirement is drawn from one lognormal distribution, the same for both servers and the same in every period. A service requirement X (in minutes) has X = exp(μ + σZ), with Z a standard normal variable, so ln X is normal with mean μ and standard deviation σ. Estimate μ and σ by maximum likelihood from all service requirements in the data, pooled over all periods and both servers. Draw the requirement of a customer when its service starts, unless it is given by the fixed service list.

**Remaining service of a customer already in service.** When a state is given with a customer in service whose total service requirement is not given, its remaining service time is drawn from the lognormal distribution conditioned on exceeding the elapsed service e. Let F be the lognormal cumulative distribution function with the fitted μ and σ. Draw U uniformly from the interval [F(e), 1), let X = F⁻¹(U), and the remaining service time is X minus e. If e is 0, this is an ordinary draw from the lognormal distribution. Because the lognormal is not memoryless, the elapsed time must be used. A customer whose total service requirement is given uses that total and does not draw from the distribution.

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
