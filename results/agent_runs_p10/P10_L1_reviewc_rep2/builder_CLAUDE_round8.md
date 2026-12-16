# Task: build a simulation model of a repair shop

You are a simulation modeler. Build a discrete-event simulation model of the repair shop described below, using the historical data in `data/`. Write the model in `sim/`.

## Rules

- Work **only inside this folder**: `C:\TwinAutoRuns\P10_L1_reviewc_rep2\builder`. Do not open, list, search or run anything outside it, for any reason. This includes the parent folder and any sibling folders.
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

**Entities.** Jobs have a type A, B or C and an arrival time. Three servers (technicians): server 1 = Technician 1, server 2 = Technician 2, server 3 = Technician 3. Technician 1 can repair types A and C. Technician 2 can repair types B and C. Technician 3 can repair types A, B and C. Each job is repaired by one technician, without interruption.

**Queue.** There is one queue of waiting jobs. It has no limit. A job joins the queue at its arrival time and leaves it when a technician starts its repair.

**Arrivals.** Jobs arrive as a Poisson process whose rate depends on the half-hour period of the day (see Input models). Each arriving job gets the next id (jobs are numbered 1, 2, 3, ... in order of arrival within the day) and a type: A, B or C, with the probabilities given in Input model 2.

**Working time.** The technicians work continuously through the day. There are no breaks. Repairs are not interrupted.

**Repair time.** The repair (service) time of a job depends on its type and, for type B, on whether Technician 3 repairs it (see Input models, item 3). A type-B repair done by Technician 3 has its own service distribution (class B3). All other repairs depend only on their type. The service time is the same for Technicians 1 and 2 and for Technician 3 for types A and C.

**Departure.** A job is in the shop from its arrival until its repair ends. When a repair ends, the job leaves the shop for good: the `depart` event is recorded at that instant, and the job is not put back into the queue. A departed job is never offered to a technician again, and it is not part of the state at `t_stop` or of any later period. Each job has exactly one `start` event and at most one `depart` event.

**Dispatch rule.** Whenever something happens (a job arrives, or a repair finishes), the free technicians are offered work in the order server 1, server 2, server 3. A free technician that is offered work takes one waiting job, chosen as follows:
1. If there is at least one waiting type-C job that this technician can repair, it takes the type-C job that has waited longest.
2. Otherwise it takes the waiting job that it can repair and that has waited longest.

"Waited longest" means the earliest arrival time; if two jobs have the same arrival time, the one with the lower id. A job's waiting time is measured from its arrival time. The technician starts the repair of the chosen job at that instant. A free technician that can take no waiting job stays free. The offer is made once to each free technician in the order above, at each instant where the rule applies. A technician that finishes a repair becomes free and is offered work in the same way.

**Order of processing at the same instant.** Events are processed one at a time in time order. If several events happen at the same instant, repair completions are processed first (in order of server number), then arrivals (in order of job id). After each event, the dispatch rule is applied.

**Window.** The simulation covers the window `[t_start, t_stop)`. The given state is taken at `t_start`; the dispatch rule is applied to that state at `t_start` (a free technician with a job it can repair starts it at `t_start`). Every event at a time `t` with `t_start <= t < t_stop` is processed. Events at `t_stop` or later are not processed. The state at `t_stop` contains only the jobs still waiting in the queue and the jobs still in repair (with their elapsed service); no departed job is in it.

**Outputs.** Computed over the window `[t_start, t_stop)`:
- `y1`: mean wait (start of repair minus arrival time) of the jobs that start repair in the window, including jobs that start at once (wait 0); NaN if no job starts in the window.
- `y2`: of the jobs that start repair in the window, the share started by Technician 3 (server 3); NaN if none start.
- `y3`: of the jobs that start repair in the window, the share whose wait is more than 15 minutes; NaN if none start.
- `y4`: the time-average number of jobs waiting (in the queue, not in repair) over the window, that is the integral of the number of waiting jobs over the window divided by the window length (`t_stop - t_start`).

### Input models

All fitted inputs are estimated from the files in the data folder given to `fit()`, as follows.
- **Times.** The `time` column of `events.csv` is in minutes. In the documented format, which has a `period` column, `time` is minutes from the start of the period, so the time from the start of the day is `30 x period + time`. If the file has no `period` column, `time` is already minutes from the start of the day. In both cases use the time from the start of the day. The period of an event is the integer part of its time from the start of the day divided by 30.
- **Job type.** The type of each job is the `type` value of its `arrive` event in `events.csv`, if that file has a `type` column. Otherwise it is the `type` of the job's arrival in `history.jsonl`.
- **Number of days.** The number of distinct `day` values in `events.csv`.
- **Other quantities.** The arrival times, start times, depart times and ids are from `events.csv`. `history.jsonl` is not needed for any other quantity.

1. **Arrivals.** Poisson process with a separate rate per half-hour period (period 0 to 15). Family: Poisson process (exponential interarrival times). Within a period with rate `lambda_p` (jobs per minute), arrivals form a Poisson process with rate `lambda_p`. Fit one rate per period: `lambda_p` = (number of `arrive` events in period `p`, summed over all days in the data) divided by (number of days in the data x 30 minutes). This is the maximum-likelihood estimate of a Poisson rate. When the arrivals of the whole period are not given (`fixed['arrivals']` is None), generate them from this process over the window.

2. **Job type.** Each arriving job is of type A, B or C independently, with probabilities `p_A`, `p_B`, `p_C` (summing to 1) that do not depend on the period of the day or on the day. Family: categorical. Fit `p_k` = (number of arrivals of type `k`, summed over all days in the data) divided by (total number of arrivals over all days in the data). The type of each arrival is taken as described above.

3. **Repair (service) time.** Lognormal distribution. Family: lognormal. Each repair belongs to one service class. The service class of a repair is its type `k` (A, B or C), except that a type-B repair done by Technician 3 (server 3) belongs to its own class, called B3. There are four classes: A, B, C and B3. For class `c`, a service time is `exp(mu_c + sigma_c * Z)` with `Z` standard normal. Class A is all type-A repairs (Technicians 1 and 3); class C is all type-C repairs (Technicians 1, 2 and 3); class B is the type-B repairs of Technician 2 only; class B3 is the type-B repairs of Technician 3 only.

  Fit `mu_c` and `sigma_c` by maximum likelihood for right-censored data. Take every repair started in the data (all days) in class `c`, and let `s` be its start time from the start of the day. A repair is either:
  - **completed**: it has a `depart` event in `events.csv` (same day, id and server). Its service requirement is `x` = depart time minus start time, both from the start of the day; or
  - **in progress at the end of its day**: it has no `depart` event. Its service requirement is only known to be at least `480 - s` (the day ends at minute 480). It is right-censored at `c_i` = `480 - s`.

  Let `phi` and `Phi` be the standard normal density and distribution function. `mu_c` and `sigma_c` maximize, over `mu` and `sigma > 0`, the sum over completed repairs of `ln phi((ln x - mu) / sigma) - ln x - ln sigma`, plus the sum over in-progress repairs of `ln(1 - Phi((ln c_i - mu) / sigma))`. Start the search from `mu` = the mean of `ln x` over the completed repairs and `sigma` = their standard deviation. `fit()` returns, for each class, the number of repairs used (`n_c`), the number of them in progress at day end, and `mu_c` and `sigma_c`, so that the fitted values can be checked against the data.

4. **Remaining service time of a job already in repair at `t_start`.** Only when its `total` is None: the job has elapsed service `e` (`elapsed`), its type is `k`, and it is served by server `s`. Its service class `c` is B3 if `k` is B and `s` is 3, otherwise `k` (see item 3). Draw the total service time from the lognormal of class `c` conditioned on exceeding `e`, that is, the remaining service is the drawn total minus `e`. Use the conditional draw by inverse-CDF sampling: draw `u` uniformly on `[F_c(e), 1)` with `F_c` the lognormal CDF for class `c`, and the total is `F_c^-1(u)`. If `F_c(e)` is 1 (numerically), the remaining service is 0. If `total` is given, use it instead.

5. **Given service times.** If `fixed['service']` is given, the service requirement of each job a server starts at or after `t_start` is taken from its list in order; if a list runs out, draw further service times from item 3 for the service class of that job and server.

### Changes from the previous version

- Input models, opening (fit sources): the time basis, the job type and the number of days are now derived from `events.csv` (type from its `type` column if present, otherwise from `history.jsonl`); `history.jsonl` is no longer used for any other quantity; previously all quantities came from `history.jsonl` or from a mixture of the two.
- Input model 1 (fit source): the arrivals of a period are the `arrive` events of `events.csv` in that period (period = integer part of time from the day start / 30), and the number of days is the number of distinct days in `events.csv`; previously taken from the `arrivals` of `history.jsonl`. Same values.
- Input model 2 (fit source): the job type from the `type` column of `events.csv` if present, otherwise from `history.jsonl`; previously from `history.jsonl` only. Same values.
- Input model 3 (estimator): `mu_c` and `sigma_c` by maximum likelihood with right-censoring: completed repairs with their depart-minus-start times, and repairs in progress at day end as right-censored at `480 - start`; previously the mean and standard deviation of the logs of all started repairs, with in-progress service values read from `history.jsonl`. Values change by less than 0.03 in mu and 0.01 in sigma. `fit()` also returns the number of censored repairs per class.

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
