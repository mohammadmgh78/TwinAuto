# Task: build a simulation model of a help desk

You are a simulation modeler. Build a discrete-event simulation model of the help desk described below, using the historical data in `data/`. Write the model in `sim/`.

## Rules

- Work **only inside this folder**: `C:\TwinAutoRuns\P01N_L1_replay_rep3\builder`. Do not open, list, search or run anything outside it, for any reason. This includes the parent folder and any sibling folders.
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

The help desk has two servers, Server 1 and Server 2, and one first-come-first-served queue. Everything below is the rule set to implement; the stochastic components are described under *Input models*.

### Logic

**Capacity and balking.** At most 8 customers may be in the system at any time, where "in the system" means waiting in the queue plus being served by Server 1 or Server 2. When a customer arrives, count the customers in the system at that instant, after every departure at that same instant has been processed (see *Order of processing*). If the count is less than 8, the customer is admitted and joins the end of the queue. If the count is 8, the customer balks: it leaves immediately, never enters the queue, and does not return. A balking customer still uses up a customer id and produces a `balk` event.

**Service.** Service is non-preemptive. A customer that starts service keeps its server until its full service requirement has elapsed, then departs. The service requirement is the same distribution for both servers.

**Server 1 start rule.** Server 1 takes the customer at the head of the queue whenever Server 1 is free and the queue is not empty. Customers in the queue are never left waiting while Server 1 is free.

**Server 2 start rule (overflow).** Server 2 starts the customer at the head of the queue only if Server 2 is free and at least 3 customers are waiting in the queue at that moment. The count is the queue length at that moment, including a customer that has just joined the queue, and it is taken before the started customer is removed from the queue. This rule is checked at two kinds of moment: when Server 2 becomes free (a departure from Server 2), and when a customer joins the queue. If the condition is false at such a moment, Server 2 stays idle until the next such moment. Once Server 2 has started a customer, it finishes that service, even if the queue drops below 3.

**Checks after every event.** After each single event (a departure or an arrival), first apply the Server 1 start rule, then the Server 2 start rule. Start rules are not applied at the start of a simulated window (see *Starting from a state*); they are applied only after events.

**Order of processing.** Events are processed in time order. Events at the same instant are processed in this order: first all departures at that instant (Server 1's departure before Server 2's, if both occur), then all arrivals at that instant in increasing customer id. After each single event, apply the checks in the paragraph above before processing the next event. A service that ends at time t is a departure at time t.

**Window.** Process every event at a time t with `t_start ≤ t < t_stop`, in the order above. Events at `t_stop` or later are not processed. Departures and arrivals that fall exactly at `t_start` are processed (after the state is taken as given). The returned state is the state at `t_stop`, after every event before `t_stop`.

**Starting from a state.** The input state is taken as it is at `t_start`, just before any event at `t_start`. No start rule is applied to it at `t_start`. Customers in the queue keep their queue order. A customer in a server with remaining service `total − elapsed` departs at `t_start + (total − elapsed)`; a customer whose remaining service is 0 departs at `t_start`. Customers' arrival times in the input state are relative to the period start and may be negative (they arrived in an earlier period); they are used as they are, including in time-in-system.

**Customer ids.** Customers arriving in the window are numbered 0, 1, 2, … in order of arrival, counting balking customers, and counting from `t_start` for simulated arrivals (for fixed arrivals, the position in the `fixed['arrivals']` list). When the input `ids` is missing, customers already in the system use: −1, −2, … for the queue (front first), −100 for the customer in Server 1, −101 for the customer in Server 2.

**Events recorded.** Each processed event is recorded as `(time, event, customer, server)` in processing order, with times relative to the period start:
- an admitted arrival: `arrive`, server `None`;
- a balking arrival: `balk`, server `None`;
- a customer starting service: `start`, with the server number (1 or 2);
- a customer finishing service: `depart`, with the server number (1 or 2).
A customer admitted to an idle server records `arrive` and then `start` at the same time. Customers already in the system at `t_start` have no `arrive` event in the window.

**Outputs over the window `[t_start, t_stop)`.**
- `y1`: the mean of (departure time − arrival time) over all customers who depart in the window. Arrival time is the arrival time as recorded (for customers from earlier periods it is negative). `y1` is NaN if no customer departs in the window.
- `y2`: the total time within the window during which Server 2 is serving a customer, divided by `t_stop − t_start`. A customer in Server 2 at `t_start` counts from `t_start`.
- `n_balk`: the number of arrivals in the window that balk.

**Returned state at `t_stop`.** Queue arrival times (in queue order) and, for each server, `arr` (arrival time), `elapsed` (service received up to `t_stop`, including any elapsed time from the input state) and `total` (the full service requirement, known for every customer in service; for a customer whose total was simulated, use the simulated value). `ids` holds the customer ids as defined above.

### Input models

**1. Arrivals.** Arrivals form a Poisson process: gaps between successive arrivals are independent exponential variables. The rate depends only on the half-hour period of the day: there is one rate λ_p per minute for each period p = 0, …, 15, constant within that period, and the same on every day. Days do not have their own random rate beyond the Poisson variation. Estimate each λ_p from the arrivals in that period over all days in the data, counting balking customers: λ_p = (number of arrivals in period p over all days) / (number of days × 30 minutes). When arrivals are simulated for a window, generate the Poisson process with rate λ_period over `[t_start, t_stop)`, starting from `t_start`.

**2. Service requirements.** Each service requirement is lognormal: S = exp(μ + σZ), where Z is a standard normal variable. There is one pair (μ, σ) for both servers, the same for all periods and all days; service requirements are independent of each other and of the arrivals. Estimate μ and σ by maximum likelihood from all service requirements in the `service` field of all records in the data: μ is the mean of log(S) and σ is the standard deviation of log(S) (divisor n).

**3. Remaining service of a customer already in service at `t_start`.** If its `total` in the input state is known (fixed to history), use it. If `total` is `None`, simulate its full requirement from the lognormal distribution conditional on exceeding its elapsed service e: when e = 0, draw S from the lognormal; when e > 0, draw U uniformly on the interval from Φ((ln e − μ)/σ) to 1, where Φ is the standard normal distribution function, and set S = exp(μ + σ Φ⁻¹(U)). The remaining service is S − e. Store S as the customer's `total`.

**4. Service requirements of customers who start in the window.** When `fixed['service']` is given, use its values in order, one per customer who starts service in the window (in start order). When the list runs out, draw from the lognormal distribution of item 2. When `fixed['service']` is `None`, draw each from the lognormal distribution of item 2.

All randomness is drawn from the `rng` passed to the simulator.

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
