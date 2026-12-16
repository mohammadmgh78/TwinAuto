# Task: build a simulation model of a warehouse

You are a simulation modeler. Build a discrete-event simulation model of the warehouse described below, using the historical data in `data/`. Write the model in `sim/`.

## Rules

- Work **only inside this folder**: `C:\TwinAutoRuns\P12_L1_twofix_rep3\builder`. Do not open, list, search or run anything outside it, for any reason. This includes the parent folder and any sibling folders.
- Put scratch files and test scripts in `tmp/`.
- Use Python with the standard library, numpy, scipy and pandas. Do not install packages.
- In every message you send, list the files you read since your previous message.
- The **System description is authoritative**. It is written by a separate **collector** agent and tells you what to build: the logic and, under *Input models*, the distribution family to use for each stochastic component. Implement the logic exactly as written, and use exactly the distribution families it names. Do not infer, estimate or correct any part of the logic, and do not choose other distribution families, from `data/history.jsonl` or `data/events.csv`, even if the data seems to disagree with it.
- Use the data only to estimate the parameters of the distributions named under *Input models*. Do not use the event log to check or reconstruct the logic.
- Ignore any scripts in `tmp/`.
- **First build** (no `sim/simulator.py` yet): build the model from the System description.
- **Rebuild** (`sim/` holds your model of the previous version): read this `CLAUDE.md` from disk, then the subsection `### Changes from the previous version` of the System description. **Change exactly the parts of `sim/fit.py` and `sim/simulator.py` that those lines concern, and nothing else.** Do not rewrite or restructure the rest of the code. If that subsection says `None`, change nothing and say so.

## Your job, and what is not your job

You build the model and make it **record what it does** (see *Interface*). It is tested separately. **Do not validate the model yourself.** In particular, do not:

- compare your simulator's outputs (`y1` to `y4`) with the recorded outputs;
- compare the events your simulator records with the recorded events.

Be direct. After building or changing the model:

- run `sim/fit.py` once on `data/` and save `sim/params.json`;
- run `simulate_period` once on one recorded state from `data/history.jsonl`, with `record=True`, to check that it runs and returns `y`, `events`, `state` and `inputs` in the required format.

Do nothing else: no further analysis of the data, no debug or check scripts, no other test runs. Do not change the stated logic to make outputs match the history.

Report what you built and why. Leave judging the model to the validation results.

## System description

### Logic

**Entities and servers.** Orders arrive over time. Each order has an id, an arrival time and a size (its number of items). Server 1 is Picker 1, server 2 is Picker 2, server 3 is the packer. Each server serves at most one order at a time.

**Queues.**
- Pick queue (`queue`): orders that have arrived and have not yet started picking. First come, first served. No limit on its length. An order joins it at its arrival time.
- Pack queue (`pack_queue`): orders whose picking has ended and that are waiting for the packer. First come, first served. No limit on its length. An order joins it at the moment its picking ends. The order being packed by server 3 is not in the pack queue.

**Picking and packing.** Picking and packing are never interrupted. When a picker finishes an order, that order joins the pack queue at that instant and the picker becomes free. When the packer finishes an order, the order leaves the system at that instant and the packer becomes free.

**Which server starts which order.**
- Picker 1 or Picker 2, when free: may start picking only if the pack queue holds fewer than 4 orders, counted at that moment (the order being packed is not counted). If the pack queue holds 4 or more orders, the picker does not start. It also starts only if the pick queue holds at least 3 orders, or the order at the head of the pick queue has waited at least 6 minutes since its arrival. If it may start, it starts the order at the head of the pick queue, which is the order that has waited longest since its arrival. The order leaves the pick queue and its wait is the start time minus its arrival time.
- Packer, when free: if the pack queue is not empty, it starts the order at the head of the pack queue. It has no other condition.

**When the rules are checked.**
- Events are processed one at a time, in time order. The events are: an order arrives, a picker finishes picking, the packer finishes packing.
- Events at the same instant are processed in this order: picking ends for server 1, then server 2, then packing ends for server 3; then arrivals, in increasing id.
- After each event, the offer loop runs. The offer loop offers work to the free servers in the order Picker 1 (server 1), Picker 2 (server 2), packer (server 3). It then repeats the same sequence of offers, again and again, until a full pass starts nothing. A picker that was blocked by the pack-queue condition may start in a later pass, because a start by the packer may have lowered the pack queue.
- Before any event at `t_start` is processed, run the offer loop once on the given state, so that a free server that can start an order at `t_start` does so.
- The rules are checked at every event, and also at the instant when the head of the pick queue reaches a wait of 6 minutes while a picker is free, the pick queue holds fewer than 3 orders and the pack queue holds fewer than 4 orders. At that instant the offer loop runs, as after an event; no event is recorded. Otherwise the rules are not checked between events.
- A service requirement is determined when the order starts service (see Input models), unless `fixed['service']` gives it.

**Outputs.** Let the window be `[t_start, t_stop)`.
- `y1`: the mean of (start of picking minus arrival) over the orders whose picking starts in the window; NaN if none.
- `y2`: the mean of (end of packing minus arrival) over the orders whose packing ends in the window; NaN if none.
- `y3`: among the orders whose picking starts in the window, the share whose wait (start of picking minus arrival) is more than 10 minutes; NaN if none.
- `y4`: the time average over the window of the number of orders in the pick queue, that is, the integral of the pick-queue length over `[t_start, t_stop)` divided by `t_stop − t_start`. Orders being picked and orders in the pack queue are not counted.

### Input models

**Arrivals.** Family: Poisson process with a separate constant rate for each half-hour period. Period `p` (p = 0 to 15) has rate λ_p, and within a period the arrivals form a homogeneous Poisson process with the rate of that period. The 16 rates are the parameters; fit each λ_p separately from the recorded arrivals of period p. Arrival times are in minutes from the period start. If `fixed['arrivals']` is given, use those arrivals instead.

**Order size.** Family: empirical distribution of the recorded order sizes, pooled over all recorded orders (one distribution, the same in every period). Fit it as the relative frequency of each observed size. Draw the size once for each simulated order, at its arrival, independently of everything else. If `fixed['arrivals']` is given, use the sizes given there.

**Picking time (servers 1 and 2).** Family: lognormal, one distribution for all pick times (both pickers, all orders, all sizes). Parameters: the mean μ and the standard deviation σ of the logarithm of the pick time, fitted to all recorded pick times together. Draw the pick time when the picking starts (or take it from `fixed['service']` when given). For an order already being picked in the given state:
- if `total` is given, the remaining time is `total − elapsed`;
- if `total` is `None`, draw the full pick time from the lognormal distribution conditioned on exceeding `elapsed`: draw `U` uniform on `(F(elapsed), 1)`, where `F` is the lognormal distribution function, set `total = F⁻¹(U)`, and the remaining time is `total − elapsed`. If `elapsed` is 0, this is an unconditioned draw.

**Packing time (server 3).** Family: lognormal, one distribution for all orders (the same in every period and for every order size). Parameters: the mean μ and the standard deviation σ of the logarithm of the pack time, fitted to all recorded pack times together (not to the pick times). Draw the pack time when the packing starts (or take it from `fixed['service']` when given). For an order already being packed in the given state:
- if `total` is given, the remaining time is `total − elapsed`;
- if `total` is `None`, draw the full pack time from the lognormal distribution conditioned on exceeding `elapsed`: draw `U` uniform on `(F(elapsed), 1)`, where `F` is the lognormal distribution function, set `total = F⁻¹(U)`, and the remaining time is `total − elapsed`. If `elapsed` is 0, this is an unconditioned draw.

### Changes from the previous version

- Packing time (server 3): was exponential with rate ν; is lognormal with its own μ and σ fitted to the recorded pack times. The remaining time of an order already being packed is drawn as for picking (conditioned on exceeding `elapsed` when `total` is `None`).

## Data (days 1–15)

- `data/history.jsonl`: one line per 30-minute period (16 periods per day; every day starts empty). Fields:
  - `day`, `period` (0–15)
  - `state`: the system state at the start of the period, in the format of the interface below (with `today`)
  - `arrivals`: the orders that arrived in the period, each `{"t": time, "id": id, "size": ...}` (`size`: the number of items in the order), times in minutes from the period start
  - `service`: `{"1": [...], "2": [...], "3": [...]}`, the service requirements (minutes) of the orders each server started in the period, in the order that server started them
  - `starts`: every start of service in the period, in order: `{"t", "server", "id", "wait", "size", "service"}` (`wait`: time since the order joined that queue; `service`: its service requirement)
  - `y1`, `y2`, `y3`, `y4`: the recorded outputs (defined below)
- `data/events.csv`: the event log, with columns `day, period, time, event, id, server`. Events are `arrive`, `start`, `depart`; `server` is 1, 2 or 3 for `start` and `depart`. Orders are numbered 1, 2, 3, … within each day in order of arrival. Servers: the two pickers (servers 1 and 2) and the packer (server 3).

## Outputs per period

- `y1`: mean wait for picking (minutes, arrival to start of picking) of the orders that **start** picking in the period, or NaN if none start
- `y2`: mean time from arrival to the end of packing of the orders whose packing **ends** in the period, or NaN if none
- `y3`: of the orders that start picking in the period, the share that waited **more than 10 minutes**, or NaN if none start
- `y4`: the time-average number of orders waiting to be picked (in `queue`) during the period

## Surrogate rules

The System description may say that a decision is given by a **surrogate**: a function of the state, fitted by the validation team to the recorded decisions. It is in `surrogates/` in this folder (`surrogate.py` and `surrogate.json`). When the description names one:

- Copy `surrogates/` into `sim/surrogates/` as it is (replace an older copy; never edit either file), and import it in `sim/simulator.py`:
  ```python
  sys.path.insert(0, str(Path(__file__).resolve().parent))
  from surrogates import surrogate as sg      # loads sim/surrogates/surrogate.json once, at import
  ```
- In `simulate_period`, keep a record of the day: `day = sg.Day(state['today'])` at the start (it makes its own copy; `today` stays unchanged), and at every event you process call `day.arrive(t, id)`, `day.start(t, server, id, wait)` and `day.complete(t, server, id, service)`, with `t` the event time, `wait` the time since the order joined that queue and `service` its service time.
- The functions take `queues`, `{queue key: [waiting order, ...]}` for every queue in the state format, and `servers`, a list of the 3 servers with `None` for a free server (any other value for a busy one), at time `t` (minutes from the period start).
- **`c1`, start or wait:** at every instant, after every other event at that instant (completions, arrivals) has been processed, take the free servers in order 1 to 3. A free server with an order it can serve waiting starts one if and only if `sg.start_now(queues, servers, day, t, j)` is `True` (`j` = 1 to 3); apply each start, and record it in `day`, before you take the next server. Then, for each server still free with an order it can serve waiting, `d = sg.next_start(queues, servers, day, t, j)`: if `d` is not `None`, schedule a check at `t + d`. A check is not an event and is not recorded: at a check, take the free servers again in the same way. Any event before the check makes you take them again anyway.
- A surrogate replaces the description's rule for that decision and nothing else.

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
    {'y': (y1, y2, y3, y4)}, plus 'events', 'state' and 'inputs' when record=True."""
```

- `params`: a dict returned by `fit()`. If `None`, use the parameters in `sim/params.json`, loaded once at import.
- `state`: the system state at time `t_start`, just before any event at `t_start` is processed: `{'next_id': n, 'queue': [order, ...], 'pack_queue': [order, ...], 'servers': [s1, s2, s3], 'today': today}`. Servers: the two pickers (servers 1 and 2) and the packer (server 3).
  - `next_id`: the number of orders that have arrived so far today. Orders are numbered 1, 2, 3, … in order of arrival within the day
  - the queues (`queue`: the orders waiting to be picked; `pack_queue`: the picked orders waiting for the packer): each waiting order is `{'id': id, 'arr': a, 'q': q, 'size': ...}`, with `arr` its arrival time and `q` the time it joined this queue; times are in minutes relative to the **period start**, so they are ≤ `t_start`. The order of the list carries no rule
  - `s1`, `s2`, `s3`: `None` if the server is free, otherwise the order it is serving, with the same fields plus `'elapsed'` (the service already received by `t_start`) and `'total'` (the full service requirement). `total` may be `None`; then draw the remaining service time given the elapsed time. If it is given, use it. A order whose `total − elapsed` is 0 ends at `t_start`
  - `today`: everything recorded since the start of the day up to `t_start`: `clock` = `{day, period, minutes}` with the minutes since the day began; `arrivals` = `[time, id, size]`; `starts` = `[time, server, id, wait]`; `completions` = `[time, server, id, service time]`; `servers` = for each server `{busy, last_completion}`. Lists are oldest first, all empty at the start of a day; times are in minutes from the period start, negative if before it. It is given, you do not return it: if a rule depends on what happened earlier in the day, work it out from `today` and track what happens after `t_start` in your own variables. Do not change it
- `period`: period of the day, 0–15
- `fixed`: `{'arrivals': list or None, 'service': dict or None}`
  - `arrivals` given: the arrivals of the **whole** period, each `{'t': time, 'id': id, 'size': ...}`, times in minutes from the period start. Use exactly these (times, ids and size) instead of simulating arrivals; arrivals before `t_start` are already in `state` and must be skipped
  - `service` given: `{"1": [...], "2": [...], "3": [...]}`, for each server the service requirements, in order, of the orders that server **starts** at or after `t_start`; if a server's list runs out, draw further ones
  - `None`: simulate that input from your fitted model. New arrivals are numbered `next_id + 1`, `next_id + 2`, … in order of time
- `rng`: a `numpy.random.Generator`. Use it for **all** randomness
- `t_start`, `t_stop`: process every event at a time `t` with `t_start ≤ t < t_stop`. Events exactly at `t_start` are processed, and the rules are applied to the given state at `t_start` itself (a free server that may start a order at `t_start` does so); events at `t_stop` or later are not. Compare times with a tolerance of 1e-6 minutes. The defaults simulate the whole period
- `y1` to `y4` are computed over `[t_start, t_stop)` (`y4` over the window's length)
- `record=True`: also return
  - `'events'`: a list of every event processed, in processing order, each a tuple `(time, event, id, server)` with `event` one of `'arrive'`, `'start'`, `'depart'`, and `server` 1, 2 or 3 for `'start'` and `'depart'` and `None` for `'arrive'`. Times are relative to the period start. An order whose picking ends joins the pack queue at that moment (its `q` becomes that time; there is no separate event); an order leaves when its packing ends.
  - `'state'`: the state at `t_stop` (after every event before `t_stop`), in the same format as the input `state` but without `'today'`: `next_id`, the queues, and the servers with `elapsed` measured up to `t_stop` and `total` filled in
  - `'inputs'`: `{'arrivals': [...], 'service': {"1": [...], "2": [...], "3": [...]}}`: the arrivals processed in the window, in the format of `fixed['arrivals']`, and for each server the service requirements of the orders it started in the window, in order (given or drawn)

The simulator must not read files at call time beyond what it loads once at import (for example `sim/params.json`). It must not read `data/` at call time.

## How you will work

You work in rounds. When you have a version ready, end your message with a line `READY FOR REVIEW` and a short summary of what you built or changed.

After each `READY FOR REVIEW`, your simulator is tested. **The results go to the collector, not to you.** The collector decides whether the System description needs to change. When it has changed, you will be asked to build again; read this file from disk and update your model to match the new description.
