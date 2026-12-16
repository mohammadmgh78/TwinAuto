# Task: build a simulation model of a clinic

You are a simulation modeler. Build a discrete-event simulation model of the clinic described below, using the historical data in `data/`. Write the model in `sim/`.

## Rules

- Work **only inside this folder**: `C:\TwinAutoRuns\P11_L1_reviewc_rep3\builder`. Do not open, list, search or run anything outside it, for any reason. This includes the parent folder and any sibling folders.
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

**Entities and resources.** Patients. Three servers: the triage nurse (server 1), Doctor 2 (server 2) and Doctor 3 (server 3). Each server serves at most one patient at a time. Patient ids are 1, 2, 3, … in order of arrival within the day (`next_id` is the last id given so far).

Each patient has two times:
- `arr`: its arrival time. It never changes.
- `q`: the time it joined its current queue. When the patient joins the triage queue (at arrival), `q` = arrival time. When the patient joins the doctor queue (at the end of its triage), `q` is reset to the triage-end time. `q` is not the arrival time once the patient is in the doctor queue.

**Queues.**
- Triage queue: first come, first served. Holds patients waiting for server 1. Patients are ordered by the time they joined it (arrival order).
- Doctor queue: holds patients waiting for server 2 or server 3. A patient enters the doctor queue only at the end of its triage (event 2 below); no other event adds a patient to it.
  - Priority: at a dispatch instant `T`, a patient is **priority** if it is urgent (`U`), or if it is routine (`R`) and `T − q` is 30 minutes or more (it has waited 30 minutes or more for a doctor). Otherwise it is not priority (a routine patient that has waited less than 30 minutes).
  - Order: all priority patients come first, earliest `q` first (the one who has waited longest for a doctor). Then all other patients (routine, waited less than 30 minutes), earliest `q` first.
  - Priority is recalculated from `T − q` at each dispatch instant. It is not stored, and no event other than the passage of time changes it.

**Events.**
1. Arrival. A new patient is created with the next id, `arr` = now, and class `U` or `R` (input model below). It joins the triage queue at now (`q` = now).
2. Triage end (server 1 finishes a patient). The patient leaves server 1 and, at that same moment, joins the doctor queue: its `q` is set to now (the triage-end time) and it is added to the doctor queue. Server 1 becomes free. The time spent in triage is not part of its wait for a doctor.
3. Consultation end (server 2 or server 3 finishes a patient). The patient leaves the system. That server becomes free.

**Starting service (dispatch rule).** Whenever something happens (an arrival, a triage end or a consultation end), and also at `t_start` before the first event, the free servers are offered patients in this order: server 1, then server 2, then server 3.
- Server 1 (triage nurse), if free and the triage queue is not empty: takes the first patient in the triage queue and starts triage on it at now. Its triage service requirement is drawn (input model below).
- Server 2 or server 3, if free and the doctor queue is not empty: takes the first patient in the doctor queue by the ordering above and starts a consultation at now. Its consultation service requirement is drawn (input model below). Record the wait = now − `q`.
- A free server that cannot take a patient stays free. Servers 2 and 3 never take patients from the triage queue; server 1 never takes patients from the doctor queue.
- Once started, service is never interrupted. No patient leaves without being seen; there is no limit on either queue.

**Order of processing.** Events are processed one at a time in time order. At each event, the event's own change is made first (for a triage end: the patient leaves server 1, joins the doctor queue with `q` = now, and server 1 becomes free; for a consultation end: the patient leaves and its server becomes free; for an arrival: the patient joins the triage queue), and then the free servers are offered patients in the order server 1, server 2, server 3 as above. Events at the same time are processed in this order: consultation ends (server 2, then server 3), then triage ends, then arrivals (in id order). After one event is fully processed (including all offers), the next event is taken.

**Simulation window.** Simulate the given state at `t_start`: first apply the dispatch rule to the given state (so a free server with a waiting patient starts it at `t_start`), then process events with `t_start ≤ t < t_stop` in time order. Every consultation or triage start at or after `t_start` counts as a start in the window. Events at `t_stop` or later are not processed. Each triage or consultation that is still in progress at `t_stop` is kept in the returned state with its `elapsed` value.

**Period boundaries.** Nothing is removed, reordered or restarted at the end of a period. The state at `t_stop` is the state from which the next period starts: every patient waiting in a queue stays in that queue with its `arr` and `q`, and every patient in service stays in service with its `elapsed` value. When one day is simulated period by period, `today` is extended by the period just simulated (its arrivals, starts and completions) before the next period is called; `today` is empty at the start of each simulated day.

**Outputs** (computed over the window `[t_start, t_stop)`):
- `y1`: mean of `wait` (= start time − `q`, the time spent in the doctor queue) over all consultations that start in the window; NaN if none start.
- `y2`: the same mean, over routine (`R`) patients who start a consultation in the window; NaN if none start.
- `y3`: among the patients who start a consultation in the window, the share whose `wait` is strictly more than 30 minutes; NaN if none start.
- `y4`: time-average number of patients in the doctor queue over the window, i.e. the integral of the doctor-queue length over `[t_start, t_stop)` divided by `t_stop − t_start`.

### Input models

1. **Arrivals.** A Poisson process with a day factor. The base rate is separate for each of the 16 half-hour periods (period index 0–15). Fit one base rate per period: `λ_p` = the number of arrivals in period `p`, summed over all days in the data, divided by (the number of days × 30 minutes). The arrivals are the entries of the `arrivals` list of the period records (one entry per arrival, with `cls`). Days differ in their arrival level, so the rate of a call is scaled by a day factor `m`, computed as follows:
   - `E` = the expected number of arrivals in the day before `t_start` of the call, using the base rates: `E` = 30 × (λ_0 + … + λ_(p−1)) + `t_start` × λ_p, where `p` is the call's `period`. (For a call in period 0, `E` = `t_start` × λ_0.)
   - `A` = the number of entries in `today['arrivals']` (all arrivals of the same day recorded up to `t_start`, including those in `state`). At the first period of a day `today` is empty, so `A` = 0. When a day is simulated period by period, `today` also holds the arrivals simulated earlier in that day, and `A` counts them.
   - `m` = (`A` + 20) / (`E` + 20), computed once at the call's `t_start`, before any event, and kept fixed for the whole call. The constant 20 is fixed. If `E` + 20 is 0, `m` = 1.
   - Within the call, arrivals form a Poisson process with rate `λ_p` × `m` per minute in period `p`, and the arrivals in the window are drawn with this rate. The factor is a multiplier of the rate, never a divisor: a day that has had more arrivals than its base rates expect (`A` above `E`) has `m` above 1, so more arrivals; a day with fewer (`A` below `E`) has `m` below 1, so fewer arrivals. When `fixed['arrivals']` is None, draw arrivals from `t_start` to `t_stop` with this process; arrivals before `t_start` are already in `state` and are not drawn. When `fixed['arrivals']` is given, use it and do not compute `m`.
2. **Class of an arriving patient.** Each arriving patient is urgent (`U`) with probability `p`, otherwise routine (`R`), independently of everything else. One value of `p` for all periods. Family: Bernoulli. Fit `p` as the share of urgent patients.
3. **Triage service requirement.** Lognormal, one distribution for all patients (both classes, all periods). Family: lognormal. Fit its parameters from all triage service times. A triage service time is the `service` field of each `starts` entry with `server` 1 in the period records (equal to the triage-end time minus the triage-start time).
4. **Consultation service requirement.** Lognormal, one distribution for all patients, the same for urgent and routine patients and for all periods. Family: lognormal. Fit its parameters by maximum likelihood to all consultation service times (the mean and the standard deviation of their logarithms). A consultation service time is the `service` field of each `starts` entry with `server` 2 or 3 in the period records (equal to the consultation-end time minus the consultation-start time).
5. **Remaining service of a patient already in service** (when `total` is None in `state`): the patient's service requirement is a lognormal of the same family as its kind (triage distribution for server 1, consultation distribution for servers 2 and 3) drawn conditional on exceeding the elapsed service `elapsed`; the remaining service is that draw minus `elapsed`. If `total` is given, use it and draw nothing. A remaining service of 0 means the service ends at `t_start`.
6. **Given service lists** (`fixed['service']` not None): for each server, use the given service requirements in order for the patients that server starts at or after `t_start`; if a list runs out, draw the rest from the distribution of that server's kind (items 3 and 4).

### Changes from the previous version
- Input model 1 (day factor): the arrival rate of a call is `λ_p` × `m` with `m` = (A + 20) / (E + 20), stated exactly as a multiplier (busy days have `m` above 1). If the builder's code uses the factor in any other form (divides by `m`, or swaps `A` and `E`), change it to this form. The definitions of `A` and `E` are unchanged from round 7.

## Data (days 1–15)

- `data/history.jsonl`: one line per 30-minute period (16 periods per day; every day starts empty). Fields:
  - `day`, `period` (0–15)
  - `state`: the system state at the start of the period, in the format of the interface below (with `today`)
  - `arrivals`: the patients that arrived in the period, each `{"t": time, "id": id, "cls": ...}` (`cls`: `U` (urgent) or `R` (routine)), times in minutes from the period start
  - `service`: `{"1": [...], "2": [...], "3": [...]}`, the service requirements (minutes) of the patients each server started in the period, in the order that server started them
  - `starts`: every start of service in the period, in order: `{"t", "server", "id", "wait", "cls", "service"}` (`wait`: time since the patient joined that queue; `service`: its service requirement)
  - `y1`, `y2`, `y3`, `y4`: the recorded outputs (defined below)
- `data/events.csv`: the event log, with columns `day, period, time, event, id, server`. Events are `arrive`, `start`, `depart`; `server` is 1, 2 or 3 for `start` and `depart`. Patients are numbered 1, 2, 3, … within each day in order of arrival. Servers: the triage nurse (server 1) and the two doctors (servers 2 and 3).

## Outputs per period

- `y1`: mean wait for a doctor (minutes, from joining the doctor queue to the start of the consultation) of the patients who **start** a consultation in the period, or NaN if none start
- `y2`: the same, for the **routine** patients only, or NaN if none start
- `y3`: of the patients who start a consultation in the period, the share that waited for a doctor **more than 30 minutes**, or NaN if none start
- `y4`: the time-average number of patients waiting for a doctor (in the doctor queue) during the period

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
- `state`: the system state at time `t_start`, just before any event at `t_start` is processed: `{'next_id': n, 'triage_queue': [patient, ...], 'doctor_queue': [patient, ...], 'servers': [s1, s2, s3], 'today': today}`. Servers: the triage nurse (server 1) and the two doctors (servers 2 and 3).
  - `next_id`: the number of patients that have arrived so far today. Patients are numbered 1, 2, 3, … in order of arrival within the day
  - the queues (`triage_queue`: the patients waiting for the nurse; `doctor_queue`: the patients waiting for a doctor): each waiting patient is `{'id': id, 'arr': a, 'q': q, 'cls': ...}`, with `arr` its arrival time and `q` the time it joined this queue; times are in minutes relative to the **period start**, so they are ≤ `t_start`. The order of the list carries no rule
  - `s1`, `s2`, `s3`: `None` if the server is free, otherwise the patient it is serving, with the same fields plus `'elapsed'` (the service already received by `t_start`) and `'total'` (the full service requirement). `total` may be `None`; then draw the remaining service time given the elapsed time. If it is given, use it. A patient whose `total − elapsed` is 0 ends at `t_start`
  - `today`: everything recorded since the start of the day up to `t_start`: `clock` = `{day, period, minutes}` with the minutes since the day began; `arrivals` = `[time, id, cls]`; `starts` = `[time, server, id, wait]`; `completions` = `[time, server, id, service time]`; `servers` = for each server `{busy, last_completion}`. Lists are oldest first, all empty at the start of a day; times are in minutes from the period start, negative if before it. It is given, you do not return it: if a rule depends on what happened earlier in the day, work it out from `today` and track what happens after `t_start` in your own variables. Do not change it
- `period`: period of the day, 0–15
- `fixed`: `{'arrivals': list or None, 'service': dict or None}`
  - `arrivals` given: the arrivals of the **whole** period, each `{'t': time, 'id': id, 'cls': ...}`, times in minutes from the period start. Use exactly these (times, ids and cls) instead of simulating arrivals; arrivals before `t_start` are already in `state` and must be skipped
  - `service` given: `{"1": [...], "2": [...], "3": [...]}`, for each server the service requirements, in order, of the patients that server **starts** at or after `t_start`; if a server's list runs out, draw further ones
  - `None`: simulate that input from your fitted model. New arrivals are numbered `next_id + 1`, `next_id + 2`, … in order of time
- `rng`: a `numpy.random.Generator`. Use it for **all** randomness
- `t_start`, `t_stop`: process every event at a time `t` with `t_start ≤ t < t_stop`. Events exactly at `t_start` are processed, and the rules are applied to the given state at `t_start` itself (a free server that may start a patient at `t_start` does so); events at `t_stop` or later are not. Compare times with a tolerance of 1e-6 minutes. The defaults simulate the whole period
- `y1` to `y4` are computed over `[t_start, t_stop)` (`y4` over the window's length)
- `record=True`: also return
  - `'events'`: a list of every event processed, in processing order, each a tuple `(time, event, id, server)` with `event` one of `'arrive'`, `'start'`, `'depart'`, and `server` 1, 2 or 3 for `'start'` and `'depart'` and `None` for `'arrive'`. Times are relative to the period start. A patient whose triage ends joins the doctor queue at that moment (its `q` becomes that time; there is no separate event); a patient leaves when the consultation ends.
  - `'state'`: the state at `t_stop` (after every event before `t_stop`), in the same format as the input `state` but without `'today'`: `next_id`, the queues, and the servers with `elapsed` measured up to `t_stop` and `total` filled in
  - `'inputs'`: `{'arrivals': [...], 'service': {"1": [...], "2": [...], "3": [...]}}`: the arrivals processed in the window, in the format of `fixed['arrivals']`, and for each server the service requirements of the patients it started in the window, in order (given or drawn)

The simulator must not read files at call time beyond what it loads once at import (for example `sim/params.json`). It must not read `data/` at call time.

## How you will work

You work in rounds. When you have a version ready, end your message with a line `READY FOR REVIEW` and a short summary of what you built or changed.

After each `READY FOR REVIEW`, your simulator is tested. **The results go to the collector, not to you.** The collector decides whether the System description needs to change. When it has changed, you will be asked to build again; read this file from disk and update your model to match the new description.
