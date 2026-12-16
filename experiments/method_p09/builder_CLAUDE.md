# Task: build a simulation model of a help desk

You are a simulation modeler. Build a discrete-event simulation model of the help desk described below, using the historical data in `data/`. Write the model in `sim/`.

## Rules

- Work **only inside this folder**: `{folder}`. Do not open, list, search or run anything outside it, for any reason. This includes the parent folder and any sibling folders.
- Put scratch files and test scripts in `tmp/`.
- Use Python with the standard library, numpy, scipy and pandas. Do not install packages.
- In every message you send, list the files you read since your previous message.
- The **System description is authoritative**. It is written by a separate **collector** agent and tells you what to build: the logic and, under *Input models*, the distribution family to use for each stochastic component. Implement the logic exactly as written (queue discipline, rules for which agent serves, thresholds), and use exactly the distribution families it names. Do not infer, estimate or correct any part of the logic, and do not choose other distribution families, from `data/history.jsonl` or `data/events.csv`, even if the data seems to disagree with it.
- Use the data only to estimate the parameters of the distributions named under *Input models*. Do not use the event log to check or reconstruct the logic (queue lengths, waits, rules for which agent serves).
- Ignore any existing code in `sim/` and scripts in `tmp/`; build from this description. Do not take parameter values or rules from them.
- **Whenever you are asked to build or rebuild the model, first read this `CLAUDE.md` file again from disk.** Do not rely on the copy you saw at the start of the session: the collector may have changed the System description since. Compare the current System description, rule by rule and input model by input model, with what your model in `sim/` implements. Update the model to match every difference, then report what changed. If nothing differs, say so explicitly and quote the lines you compared.

## Your job, and what is not your job

You build the model and make it **record what it does** (see *Interface*). It is tested separately. **Do not validate the model yourself.** In particular, do not:

- compare your simulator's outputs (`y1` to `y4`) with the recorded outputs;
- compare the events your simulator records with the recorded events.

You may:

- analyse the data to estimate the parameters of the input models named in the System description only;
- fit those input models and check them against the recorded **inputs** (arrival times, service times). If a named family fits poorly, say so in your report, but do not replace it;
- run your simulator on states and inputs you make up, to debug it: check that it runs, follows the stated rules, and records its events and end state correctly. Do not change the stated logic to make outputs match the history.

Report what you built and why. Leave judging the model to the validation results.

## System description

*Not written yet. The collector writes this section: the system logic and, under Input models, the distribution family for each stochastic component.*

## Data (days 1–15)

- `data/history.jsonl`: one line per 30-minute period (16 periods per day, day starts empty). Fields:
  - `day`, `period` (0–15)
  - `state`: the system state at the start of the period (see the interface below)
  - `arrivals`: arrival times of the callers within the period, in minutes from the period start
  - `service`: `{"1": [...], "2": [...], "3": [...]}`, the service requirements (minutes) of the calls each agent started during the period, in the order that agent started them
  - `starts`: the calls that started service during the period, `[time, agent, wait]`, in order
  - `y1`, `y2`, `y3`, `y4`: the recorded outputs (defined below)
- `data/events.csv`: the event log, with columns `day, period, time, event, customer, agent`. Events are `arrive`, `start`, `depart`; `agent` is 1, 2 or 3 for `start` and `depart`. Customer ids are numbered within each period: arrivals of the period are 0, 1, 2, … in order of arrival; callers already in the system at the period start have negative ids (−1, −2, … for the queue in order of arrival, the earliest first; −100, −101, −102 for the callers with Agent 1, 2 and 3).

## Outputs per period

- `y1`: mean wait (minutes, arrival to start of service) of the calls that **start** service during the period (also those that start at once on arrival, with wait 0), or NaN if none start
- `y2`: of the calls that start service during the period, the share started by **Agent 3**, or NaN if none start
- `y3`: of the calls that start service during the period, the share that waited **more than 2 minutes**, or NaN if none start
- `y4`: the time-average number of callers waiting (in the queue, not in service) during the period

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
    {'y': (y1, y2, y3, y4)}, plus 'events' and 'state' when record=True."""
```

- `params`: a dict returned by `fit()`. If `None`, use the parameters in `sim/params.json`, loaded once at import.
- `state`: the system state at time `t_start`, just before any event at `t_start` is processed: `{'queue': [c, ...], 'servers': [s1, s2, s3], 'today': today, 'ids': ids}`
  - `queue`: the waiting callers in order of arrival (earliest first), each `{'arr': a}`; times are in minutes relative to the **period start**, so they are ≤ `t_start`
  - `s1`, `s2`, `s3`: the three agents, `None` if not serving a call, otherwise `{'arr': a, 'elapsed': e, 'total': s_or_None}`: the caller's arrival time, the service time already received by `t_start`, and the full service requirement. `total` may be `None`; then simulate the remaining service time given the elapsed time. If it is given, use it. A call whose `total − elapsed` is 0 ends at `t_start`
  - `today`: everything recorded since the start of the day up to `t_start`: `clock` = `{day, period, minutes}` with the minutes since the day began; `arrivals` = `[time]`; `starts` = `[time, agent, wait]`; `completions` = `[time, agent, service time]`; `agents` = for each agent `{busy, last_completion}`, whether it is serving a call and the time it last finished a call (`None` if not yet today). Lists are oldest first, all empty at the start of a day; times are in minutes from the period start, negative if before it. It is given, you do not return it: if a rule depends on what happened earlier in the day, use it and add what happens after `t_start` in your own variables. Do not change it
  - `ids` (optional): `{'queue': [id, ...], 'servers': [id_or_None, ...]}`, the customer ids of the waiting callers and of the callers in service. If it is missing, use the ids of `events.csv`: −1, −2, … for the queue, earliest first, and −100, −101, −102 for the agents' callers
- `period`: period of the day, 0–15
- `fixed`: `{'arrivals': list or None, 'service': dict or None}`
  - `arrivals` given: the arrival times in the **whole** period, in minutes from the period start. Use exactly these times instead of simulating arrivals; arrivals before `t_start` are already in `state` and must be skipped. The customer id of an arrival is its position among all arrivals of the period in order of time (0, 1, 2, …), as in `events.csv`
  - `service` given: `{"1": [...], "2": [...], "3": [...]}`, for each agent the service requirements, in order, of the calls that agent **starts** at or after `t_start`; if an agent's list runs out, simulate further ones
  - `None`: simulate that input from your fitted model. If arrivals are simulated, arrivals from `t_start` on are numbered 0, 1, 2, … in order of time
- `rng`: a `numpy.random.Generator`. Use it for **all** randomness
- `t_start`, `t_stop`: simulate from `t_start` and process every event at a time `t` with `t_start ≤ t < t_stop`. Events exactly at `t_start` are processed; events at `t_stop` or later are not. The defaults simulate the whole period
- `y1` to `y4` are computed over `[t_start, t_stop)`, from the calls that start service in that window (`y4` over the window's length)
- `record=True`: also return
  - `'events'`: a list of every event processed, in processing order, each as a tuple `(time, event, customer, agent)` with `event` one of `'arrive'`, `'start'`, `'depart'`, `customer` the customer id, and `agent` 1, 2 or 3 for `'start'` and `'depart'` and `None` otherwise. Times are relative to the period start, as in `events.csv`
  - `'state'`: the state at `t_stop` (after every event before `t_stop`), in the same format as the input `state` including `'ids'` but without `'today'`, with the queue in order of arrival, `elapsed` measured up to `t_stop` and `total` filled in for every call in service

The simulator must not read files at call time beyond what it loads once at import (for example `sim/params.json`). It must not read `data/` at call time.

## How you will work

You work in rounds. When you have a version ready, end your message with a line `READY FOR REVIEW` and a short summary of what you built or changed.

After each `READY FOR REVIEW`, your simulator is tested. **The results go to the collector, not to you.** The collector decides whether the System description needs to change. When it has changed, you will be asked to build again; read this file from disk and update your model to match the new description.
