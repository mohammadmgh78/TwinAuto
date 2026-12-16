# Task: build a simulation model of a repair shop

You are a simulation modeler. Build a discrete-event simulation model of the repair shop described below, using the historical data in `data/`. Write the model in `sim/`.

## Rules

- Work **only inside this folder**: `{folder}`. Do not open, list, search or run anything outside it, for any reason. This includes the parent folder and any sibling folders.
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

*Not written yet. The collector writes this section: the system logic and, under Input models, the distribution family for each stochastic component.*

## Data (days 1–15)

- `data/history.jsonl`: one line per 30-minute period (16 periods per day; every day starts empty). Fields:
  - `day`, `period` (0–15)
  - `state`: the system state at the start of the period, in the format of the interface below (with `today`)
  - `arrivals`: the jobs that arrived in the period, each `{"t": time, "id": id, "type": ...}` (`type`: the job type, `A`, `B` or `C`), times in minutes from the period start
  - `service`: `{"1": [...], "2": [...], "3": [...]}`, the service requirements (minutes) of the jobs each server started in the period, in the order that server started them
  - `starts`: every start of service in the period, in order: `{"t", "server", "id", "wait", "type", "service"}` (`wait`: time since the job joined that queue; `service`: its service requirement)
  - `y1`, `y2`, `y3`, `y4`: the recorded outputs (defined below)
- `data/events.csv`: the event log, with columns `day, period, time, event, id, server`. Events are `arrive`, `start`, `depart`; `server` is 1, 2 or 3 for `start` and `depart`. Jobs are numbered 1, 2, 3, … within each day in order of arrival. Servers: the three technicians (server 1 = Technician 1, 2 = Technician 2, 3 = Technician 3).

## Outputs per period

- `y1`: mean wait (minutes, arrival to start of repair) of the jobs that **start** repair in the period (also those that start at once, with wait 0), or NaN if none start
- `y2`: of the jobs that start repair in the period, the share started by **Technician 3**, or NaN if none start
- `y3`: of the jobs that start repair in the period, the share that waited **more than 15 minutes**, or NaN if none start
- `y4`: the time-average number of jobs waiting (not in repair) during the period

## Surrogate rules

The System description may say that a decision is given by a **surrogate**: a function of the state, fitted by the validation team to the recorded decisions. It is in `surrogates/` in this folder (`surrogate.py` and `surrogate.json`). When the description names one:

- Copy `surrogates/` into `sim/surrogates/` as it is (replace an older copy; never edit either file), and import it in `sim/simulator.py`:
  ```python
  sys.path.insert(0, str(Path(__file__).resolve().parent))
  from surrogates import surrogate as sg      # loads sim/surrogates/surrogate.json once, at import
  ```
- In `simulate_period`, keep a record of the day: `day = sg.Day(state['today'])` at the start (it makes its own copy; `today` stays unchanged), and at every event you process call `day.arrive(t, id, type)`, `day.start(t, server, id, wait)` and `day.complete(t, server, id, service)`, with `t` the event time, `type` the job's `type` value, `wait` the time since the job joined that queue and `service` its service time.
- The functions take `queues`, `{queue key: [waiting job, ...]}` for every queue in the state format, and `servers`, a list of the 3 servers with `None` for a free server (any other value for a busy one), at time `t` (minutes from the period start).
- **`c1`, start or wait:** at every instant, after every other event at that instant (completions, arrivals) has been processed, take the free servers in order 1 to 3. A free server with a job it can serve waiting starts one if and only if `sg.start_now(queues, servers, day, t, j)` is `True` (`j` = 1 to 3); apply each start, and record it in `day`, before you take the next server. Then, for each server still free with a job it can serve waiting, `d = sg.next_start(queues, servers, day, t, j)`: if `d` is not `None`, schedule a check at `t + d`. A check is not an event and is not recorded: at a check, take the free servers again in the same way. Any event before the check makes you take them again anyway.
- **`c2`, which class:** when server `j` starts a job, the class of the job it takes is `sg.which_class(queues, servers, day, t, j)`; which job of that class it takes is as the description says.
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
- `state`: the system state at time `t_start`, just before any event at `t_start` is processed: `{'next_id': n, 'queue': [job, ...], 'servers': [s1, s2, s3], 'today': today}`. Servers: the three technicians (server 1 = Technician 1, 2 = Technician 2, 3 = Technician 3).
  - `next_id`: the number of jobs that have arrived so far today. Jobs are numbered 1, 2, 3, … in order of arrival within the day
  - the queues (`queue`: the jobs waiting for a technician): each waiting job is `{'id': id, 'arr': a, 'q': q, 'type': ...}`, with `arr` its arrival time and `q` the time it joined this queue; times are in minutes relative to the **period start**, so they are ≤ `t_start`. The order of the list carries no rule
  - `s1`, `s2`, `s3`: `None` if the server is free, otherwise the job it is serving, with the same fields plus `'elapsed'` (the service already received by `t_start`) and `'total'` (the full service requirement). `total` may be `None`; then draw the remaining service time given the elapsed time. If it is given, use it. A job whose `total − elapsed` is 0 ends at `t_start`
  - `today`: everything recorded since the start of the day up to `t_start`: `clock` = `{day, period, minutes}` with the minutes since the day began; `arrivals` = `[time, id, type]`; `starts` = `[time, server, id, wait]`; `completions` = `[time, server, id, service time]`; `servers` = for each server `{busy, last_completion}`. Lists are oldest first, all empty at the start of a day; times are in minutes from the period start, negative if before it. It is given, you do not return it: if a rule depends on what happened earlier in the day, work it out from `today` and track what happens after `t_start` in your own variables. Do not change it
- `period`: period of the day, 0–15
- `fixed`: `{'arrivals': list or None, 'service': dict or None}`
  - `arrivals` given: the arrivals of the **whole** period, each `{'t': time, 'id': id, 'type': ...}`, times in minutes from the period start. Use exactly these (times, ids and type) instead of simulating arrivals; arrivals before `t_start` are already in `state` and must be skipped
  - `service` given: `{"1": [...], "2": [...], "3": [...]}`, for each server the service requirements, in order, of the jobs that server **starts** at or after `t_start`; if a server's list runs out, draw further ones
  - `None`: simulate that input from your fitted model. New arrivals are numbered `next_id + 1`, `next_id + 2`, … in order of time
- `rng`: a `numpy.random.Generator`. Use it for **all** randomness
- `t_start`, `t_stop`: process every event at a time `t` with `t_start ≤ t < t_stop`. Events exactly at `t_start` are processed, and the rules are applied to the given state at `t_start` itself (a free server that may start a job at `t_start` does so); events at `t_stop` or later are not. Compare times with a tolerance of 1e-6 minutes. The defaults simulate the whole period
- `y1` to `y4` are computed over `[t_start, t_stop)` (`y4` over the window's length)
- `record=True`: also return
  - `'events'`: a list of every event processed, in processing order, each a tuple `(time, event, id, server)` with `event` one of `'arrive'`, `'start'`, `'depart'`, and `server` 1, 2 or 3 for `'start'` and `'depart'` and `None` for `'arrive'`. Times are relative to the period start. A job leaves the shop when its repair ends.
  - `'state'`: the state at `t_stop` (after every event before `t_stop`), in the same format as the input `state` but without `'today'`: `next_id`, the queues, and the servers with `elapsed` measured up to `t_stop` and `total` filled in
  - `'inputs'`: `{'arrivals': [...], 'service': {"1": [...], "2": [...], "3": [...]}}`: the arrivals processed in the window, in the format of `fixed['arrivals']`, and for each server the service requirements of the jobs it started in the window, in order (given or drawn)

The simulator must not read files at call time beyond what it loads once at import (for example `sim/params.json`). It must not read `data/` at call time.

## How you will work

You work in rounds. When you have a version ready, end your message with a line `READY FOR REVIEW` and a short summary of what you built or changed.

After each `READY FOR REVIEW`, your simulator is tested. **The results go to the collector, not to you.** The collector decides whether the System description needs to change. When it has changed, you will be asked to build again; read this file from disk and update your model to match the new description.
