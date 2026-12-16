# Task: build a simulation model of a clinic

You are a simulation modeler. Build a discrete-event simulation model of the clinic described below, using the historical data in `data/`. Write the model in `sim/`.

## Rules

- Work **only inside this folder**: `C:\TwinAutoRuns\P11_L1_reviewc_rep1\builder`. Do not open, list, search or run anything outside it, for any reason. This includes the parent folder and any sibling folders.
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

**Queues.**
- Triage queue: first come, first served. Holds patients waiting for server 1.
- Doctor queue: holds patients waiting for server 2 or server 3. Order: all urgent (`U`) patients in the doctor queue come before all routine (`R`) patients. Among patients of the same class, the patient with the earliest `q` (the time it joined the doctor queue) comes first, i.e. the one who has waited longest for a doctor.

**Events.**
1. Arrival. A new patient is created with the next id and arrival time = now. Its class is `U` or `R` (input model below). It joins the triage queue at now (its `q` = now).
2. Triage end (server 1 finishes a patient). Its steps, in this order: (a) the patient leaves server 1, keeping its `id`, `arr` and `cls`; (b) the patient is added to the doctor queue at that moment with `q` = now; (c) server 1 becomes free. Step (b) is the only way a patient enters the doctor queue, so every patient who finishes triage must be in the doctor queue, waiting for a doctor, until its consultation starts.
3. Consultation end (server 2 or server 3 finishes a patient). The patient leaves the system. That server becomes free.

**Starting service (dispatch rule).** Whenever something happens (an arrival, a triage end or a consultation end), and also at `t_start` before the first event, the free servers are offered patients in this order: server 1, then server 2, then server 3.
- Server 1 (triage nurse), if free and the triage queue is not empty: takes the first patient in the triage queue and starts triage on it at now. Its triage service requirement is drawn (input model below).
- Server 2 or server 3, if free and the doctor queue is not empty: takes the first patient in the doctor queue by the ordering above and starts a consultation at now. Its consultation service requirement is drawn (input model below). Record the wait = now − `q`.
- A free server that cannot take a patient stays free. Servers 2 and 3 never take patients from the triage queue; server 1 never takes patients from the doctor queue.
- Once started, service is never interrupted. No patient leaves without being seen; there is no limit on either queue.

**Order of processing.** Events are processed one at a time in time order. At each event, the event's own change is made first (for a triage end: the patient joins the doctor queue and server 1 becomes free; for a consultation end: the patient leaves and its server becomes free; for an arrival: the patient joins the triage queue), and then the free servers are offered patients in the order server 1, server 2, server 3 as above. Events at the same time are processed in this order: consultation ends (server 2, then server 3), then triage ends, then arrivals (in id order). After one event is fully processed (including all offers), the next event is taken.

**Simulation window.** Simulate the given state at `t_start`: first apply the dispatch rule to the given state (so a free server with a waiting patient starts it at `t_start`), then process events with `t_start ≤ t < t_stop` in time order. Every consultation or triage start at or after `t_start` counts as a start in the window. Events at `t_stop` or later are not processed. Each triage or consultation that is still in progress at `t_stop` is kept in the returned state with its `elapsed` value.

**Outputs** (computed over the window `[t_start, t_stop)`):
- `y1`: mean of `wait` (= start time − `q`, the time spent in the doctor queue) over all consultations that start in the window; NaN if none start.
- `y2`: the same mean, over routine (`R`) patients who start a consultation in the window; NaN if none start.
- `y3`: among the patients who start a consultation in the window, the share whose `wait` is strictly more than 30 minutes; NaN if none start.
- `y4`: time-average number of patients in the doctor queue over the window, i.e. the integral of the doctor-queue length over `[t_start, t_stop)` divided by `t_stop − t_start`.

### Input models

**Fitting data.** `fit(data_dir)` reads `history.jsonl` and `events.csv` in `data_dir` (same format as `data/`). `events.csv` has the columns `day, period, time, event, id, server`; `time` is in minutes from the start of the period (between 0 and 30), and `period` is the period of the row. Arrival counts come from `events.csv`: each row with `event` = `arrive` is one arrival, counted by its `day` and `period`; a day and period with no such row has count 0 (15 days × 16 periods are counted). The class of each arrival comes from `history.jsonl`: `arrivals` gives the arrivals of the period, each with its `cls`. The service requirements come from `events.csv`. The triage duration of a patient is its `depart` time minus its `start` time on server 1; the consultation duration is its `depart` minus its `start` on server 2 or 3. Pair the rows by `day`, `id` and `server`, with times as absolute day minutes (`30 × period + time`). A service with a `start` row but no `depart` row is not used: `events.csv` is cut at the end of each day, so these are the services still running at that point. Each triage and consultation duration that is used is one observation. Fit by maximum likelihood: the arrival rate of a period is the number of arrivals in that period over all days, divided by (number of days × 30 minutes); `p` is the share of urgent arrivals; each lognormal is fitted by maximum likelihood to the logs of its values. The shape `k` of `D` is fitted by maximum likelihood to the daily totals: one total per day, the number of `arrive` rows of that day in `events.csv`. The daily total is negative binomial with size `k` and success probability `k / (k + μ)`, where `μ` = 30 × (sum of the 16 fitted rates `λ_p`).

The shape `j` of `F` is estimated, not by maximum likelihood, with this rule. Let `n[d,p]` be the number of `arrive` rows of day `d`, period `p` in `events.csv`, and `T[d]` the day's total. Let `E[d,p] = (T[d] / μ) · 30 · λ_p`. Let `R = Σ over all days and periods of (n[d,p] − E[d,p])² / E[d,p]`, divided by (number of days × 16 − 30). Then `j = (μ / 16) / (R − 1)`.

The service requirements of items 3 and 4 are the paired durations defined in *Fitting data*.

1. **Arrivals.** A Poisson process with two gamma factors that multiply the rate: one for the day and one for the period. The base rate is separate for each of the 16 half-hour periods (period index 0–15): `λ_p` per minute, fitted as one rate per period. Each day has one day factor `D` (a single number for the whole day), and each period of each day has its own period factor `F`. Family of `D`: gamma with mean 1 and shape `k`. Family of `F`: gamma with mean 1 and shape `j`. Within period `p` of that day the arrivals form a Poisson process with rate `D·F·λ_p` per minute, and the window of a call uses the rate of its `period`. Fit `k` and `j` (see *Fitting data*). Gamma draws are given by shape and rate (rate = 1 / scale). A call simulates only part of the day and of the period, so in every call draw the factors again from their conditional distributions given the arrivals already recorded in `today`:
   - let `N` be the number of entries of `today['arrivals']` (all arrivals before `t_start`), and `E = Σ 30·λ_q` over the full earlier periods `q` of the day, plus `λ_period · t_start` (`t_start` in minutes from the period start); draw `D` from the gamma distribution with shape `k + N` and rate `k + E`;
   - let `N_p` be the number of entries of `today['arrivals']` whose time `t` satisfies `0 ≤ t < t_start` (the arrivals of the current period so far); draw `F` from the gamma distribution with shape `j + N_p` and rate `j + D·λ_period·t_start`.
   Use `D·F·λ_period` as the rate for the arrivals from `t_start` to `t_stop`. When `fixed['arrivals']` is None, draw arrivals from `t_start` to `t_stop` with this process; arrivals before `t_start` are already in `state` and are not drawn.
2. **Class of an arriving patient.** Each arriving patient is urgent (`U`) with probability `p`, otherwise routine (`R`), independently of everything else. One value of `p` for all periods. Family: Bernoulli. Fit `p` as the share of urgent patients.
3. **Triage service requirement.** Lognormal, one distribution for all patients (both classes, all periods). Family: lognormal. Fit its parameters from all triage service times.
4. **Consultation service requirement.** Lognormal, one distribution for all patients, the same for urgent and routine patients and for all periods. Family: lognormal. Fit its parameters from all consultation service times.
5. **Remaining service of a patient already in service** (when `total` is None in `state`): the patient's service requirement is a lognormal of the same family as its kind (triage distribution for server 1, consultation distribution for servers 2 and 3) drawn conditional on exceeding the elapsed service `elapsed`; the remaining service is that draw minus `elapsed`. If `total` is given, use it and draw nothing. A remaining service of 0 means the service ends at `t_start`.
6. **Given service lists** (`fixed['service']` not None): for each server, use the given service requirements in order for the patients that server starts at or after `t_start`; if a list runs out, draw the rest from the distribution of that server's kind (items 3 and 4).

### Changes from the previous version

- Input model 1 (Arrivals): before, the rate in each period was `D·λ_p` with one day factor `D` only. Now the rate is `D·F·λ_p`: a period factor `F` (gamma, mean 1, shape `j`) is added, drawn in every call from its conditional given the arrivals already in the current period (`N_p`), and `D` is drawn as before. Reason: round-3 report, problem 1 (congested periods still too rare): after the day factor, the counts of arrivals within each day are still overdispersed (ratio 1.54, 210 df).
- Fitting data: added the shape `j` of `F`, estimated by the moment rule written there (`j` = 7.6 on the 15 days). Added the source of the service requirements (later changed, see the last bullet). Reason: round-3 report, problem 2 (the fit cannot be checked from the reviewer's data; the event-log source the report suggests would drop the longest services).
- Fitting data, arrival counts: the counts per day and period (used for the rates, `k` and `j`) now come from the `arrive` rows of `events.csv`, counted by `day` and `period`, with 0 for a missing cell. Before: from the `arrivals` of `history.jsonl`. The values are identical in all 240 cells, so the fitted values should not change. Class and service times still come from `history.jsonl`. Reason: round-4 report, problem 2 (the reviewer's copy of `data/` has `events.csv` but not `history.jsonl`).
- Fitting data, file layout: stated the columns of `events.csv` (`day, period, time, event, id, server`) and its time convention (minutes from the start of the period, between 0 and 30). Before: not stated. The values do not change. Reason: round-5 report, problem 1 (`fit.py` read a period column and a day-based time that this layout does not match).
- Fitting data, service requirements (this round): the triage and consultation durations are now `depart` minus `start` for each patient and server, paired by `day`, `id` and `server` in `events.csv`; a `start` with no `depart` is not used. Before: the `service` values of `starts` in `history.jsonl`. Checked on `data/`: consultation mean 10.17 (was 10.18), log-mean 2.188 (was 2.190), log-sd 0.510 (was 0.509); triage mean 3.08 (was 3.09). So the parameters change only slightly. The class of each arrival still comes from `history.jsonl`. Reason: round-6 report, problem 1 (the durations must come from `events.csv`, which the reviewer's copy has).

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
