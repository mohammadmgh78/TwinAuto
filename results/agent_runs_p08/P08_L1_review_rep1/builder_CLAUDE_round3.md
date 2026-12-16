# Task: build a simulation model of a call centre

You are a simulation modeler. Build a discrete-event simulation model of the call centre described below, using the historical data in `data/`. Write the model in `sim/`.

## Rules

- Work **only inside this folder**: `C:\TwinAutoRuns\P08_L1_review_rep1\builder`. Do not open, list, search or run anything outside it, for any reason. This includes the parent folder and any sibling folders.
- Put scratch files and test scripts in `tmp/`.
- Use Python with the standard library, numpy, scipy and pandas. Do not install packages.
- In every message you send, list the files you read since your previous message.
- The **System description is authoritative**. It is written by a separate **collector** agent and tells you what to build: the logic and, under *Input models*, the distribution family to use for each stochastic component. Implement the logic exactly as written (queue discipline, rules for which customer is served, thresholds), and use exactly the distribution families it names. Do not infer, estimate or correct any part of the logic, and do not choose other distribution families, from `data/history.jsonl` or `data/events.csv`, even if the data seems to disagree with it.
- Use the data only to estimate the parameters of the distributions named under *Input models*. Do not use the event log to check or reconstruct the logic (queue lengths, waits, rules for which customer is served).
- Ignore any existing code in `sim/` and scripts in `tmp/`; build from this description. Do not take parameter values or rules from them.
- **Whenever you are asked to build or rebuild the model, first read this `CLAUDE.md` file again from disk.** Do not rely on the copy you saw at the start of the session: the collector may have changed the System description since. Compare the current System description, rule by rule and input model by input model, with what your model in `sim/` implements. Update the model to match every difference, then report what changed. If nothing differs, say so explicitly and quote the lines you compared.

## Your job, and what is not your job

You build the model and make it **record what it does** (see *Interface*). It is tested separately. **Do not validate the model yourself.** In particular, do not:

- compare your simulator's outputs (`y1`, `y2`) with the recorded outputs;
- compare the events your simulator records with the recorded events.

You may:

- analyse the data to estimate the parameters of the input models named in the System description only;
- fit those input models and check them against the recorded **inputs** (arrival times, service times). If a named family fits poorly, say so in your report, but do not replace it;
- run your simulator on states and inputs you make up, to debug it: check that it runs, follows the stated rules, and records its events and end state correctly. Do not change the stated logic to make outputs match the history.

Report what you built and why. Leave judging the model to the validation results.

## System description

### Logic

**Entities.** Two customer types: Premium (`P`) and Standard (`S`). Three agents, numbered 1, 2 and 3. One waiting queue with no limit on its length. A customer is either waiting in the queue, in service at an agent, or gone.

**Calls and patience.** Each customer calls at an arrival instant (arrival process in *Input models*). At the call, the customer's patience is drawn (see *Input models*). A waiting customer hangs up at the instant its wait (the time since its arrival) reaches its patience. It then leaves the system, is recorded as a hang-up at that instant, and does not call again. A customer in service never hangs up.

**Start of service at a call.** If at least one agent is free at the arrival instant, the customer starts service at once with the lowest-numbered free agent. Otherwise the customer joins the end of the queue.

**Service.** Service is non-preemptive. When a customer starts service, its service time is drawn (see *Input models*). The customer departs when its service has lasted that long, and the agent becomes free at that instant.

**Agent becomes free.** When an agent becomes free and one or more customers are waiting, the agent takes exactly one customer. Let S* be the longest-waiting Standard customer (earliest arrival among the waiting Standard customers), and let its wait be the time from its arrival to the current instant. Then:
1. If S* exists and its wait is at least 2 minutes (a wait of exactly 2 minutes qualifies):
   - if no Premium customer is waiting, the agent takes S*;
   - if at least one Premium customer is waiting, the agent takes S* with probability p, and otherwise takes the longest-waiting Premium customer. p is drawn as in *Input models*, 4. The draw is made independently each time this rule applies.
2. Otherwise (no Standard customer is waiting, or S* has waited less than 2 minutes): if a Premium customer is waiting, the agent takes the longest-waiting Premium customer; if none is waiting, the agent takes S*.

"Longest-waiting" means the earliest arrival among the waiting customers of the type named. The taken customer starts service at once with that agent. If no customer is waiting, the agent stays free.

**Order of processing at the same instant.** At any instant t, the events at t are processed in this order. Each step is completed before the next step begins.
1. Every service completion at t, in agent order 1, 2, 3. Each freed agent applies the rule *Agent becomes free* at t.
2. Every hang-up at t: each waiting customer whose wait reaches its patience at t, and that is still waiting after step 1, leaves the queue. A customer whose patience ends at t is therefore served, not hung up, if an agent becomes free at t.
3. Every call at t: a Premium call before a Standard call. Each applies the rule *Start of service at a call*, in turn.

**Outputs.** The window is [t_start, t_stop): an event at t is counted if t_start ≤ t < t_stop. Wait means the instant of starting service (or of hanging up) minus the arrival instant. For a customer who starts service at its arrival instant, the wait is 0.
- `y1`: the mean wait of the Premium customers who start service in the window; NaN if none start.
- `y2`: the same for Standard customers.
- `y3`: among the Premium customers who leave the queue in the window (by starting service, including at once on arrival, or by hanging up), the share who hang up; NaN if none leave.
- `y4`: the same for Standard customers.

### Input models

**1. Calls (arrival process).** Premium calls and Standard calls follow two independent Poisson processes. Each type has its own rate in each of the 16 half-hour periods of the day; the rate is constant within a period. Fit one rate per type and per period. A simulation that starts inside a period uses that period's rates from its start instant onward; a Poisson process has no memory, so no draw depends on earlier calls.

**2. Patience.** Each customer's patience is drawn at its call from a Weibull distribution (two parameters: shape and scale). Premium and Standard customers have separate Weibull distributions, each with its own shape and scale; fit one pair per type. Neither distribution varies by period. For a customer already waiting at the start of the simulation, having waited a time w, the patience is drawn from the Weibull distribution of its type, conditional on exceeding w.

**3. Service times.** Each service time is drawn when service starts, from one lognormal distribution (two parameters: the mean and the standard deviation of the logarithm of the service time). The same distribution applies to Premium and Standard customers, to all three agents, and to every period. For a customer already in service at the start of the simulation, with elapsed service e and unknown total service time, the total is drawn from the lognormal distribution conditional on exceeding e; the remaining service is the total minus e. A customer whose total equals e departs at the start instant.

**4. Standard-customer probability above 2 minutes.** The probability p in rule 1 of *Agent becomes free* is one constant, the same in every period and for every agent. It is a Bernoulli probability: each time rule 1 applies with a Premium customer waiting, one independent draw decides whether S* is taken. Fit p from the history as the share of the decisions that took a Standard customer, among the decisions in which an agent became free, a Premium and a Standard customer were waiting, and the longest-waiting Standard customer had waited at least 2 minutes. A decision is a customer taken from the queue at the instant an agent becomes free (a start of service with a wait greater than 0 at the instant of a service completion on the same agent). The waiting customers at that instant are those who had arrived before it and had not yet started service or hung up.

## Data (days 1–15)

- `data/history.jsonl`: one line per 30-minute period (16 periods per day, day starts empty). Fields:
  - `day`, `period` (0–15)
  - `state`: the system state at the start of the period (see the interface below)
  - `arrivals_premium`, `arrivals_standard`: arrival times of each type within the period, in minutes from the period start
  - `service`: service requirements (minutes) of the customers who started service during the period, in the order they started (both types together)
  - `starts`: the customers who started service during the period, `[time, type, agent, wait]`, in order
  - `hangups`: the customers who hung up during the period, `[time, type, wait]`, in order
  - `y1`, `y2`, `y3`, `y4`: the recorded outputs (defined below)
- `data/events.csv`: the event log, with columns `day, period, time, event, customer, type, agent`. Events are `arrive`, `start`, `depart`, `hangup`; `type` is `P` (Premium) or `S` (Standard); `agent` is 1, 2 or 3 for `start` and `depart`. Customer ids are numbered within each period: arrivals of the period are 0, 1, 2, … in order of arrival (both types together, a Premium first if two arrive at the same time); customers already in the system at the period start have negative ids (−1, −2, … for the queue in order of arrival, the earliest first; −100, −101, −102 for the customers with Agent 1, 2 and 3).

## Outputs per period

- `y1`: mean wait (minutes, arrival to start of service) of the **Premium** customers who **start** service during the period, or NaN if none start
- `y2`: the same for **Standard** customers
- `y3`: of the **Premium** customers who leave the queue during the period (start service, also at once on arrival, or hang up), the share who hang up, or NaN if none leave the queue
- `y4`: the same for **Standard** customers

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
  - `queue`: the waiting customers in order of arrival (earliest first), each `{'arr': a, 'cls': 'P' or 'S', 'patience': p}`; times are in minutes relative to the **period start**, so they are ≤ `t_start`. `patience` is present only when patience is fixed to history (see `fixed`): a number means the customer hangs up when its wait reaches it; `None` means the customer does not hang up. When patience is simulated it is absent: draw the customer's patience given that it has already waited `t_start − arr`
  - `s1`, `s2`, `s3`: the three agents, `None` if idle, otherwise `{'arr': a, 'cls': 'P' or 'S', 'elapsed': e, 'total': s_or_None}`: the customer's arrival time and type, the service time already received by `t_start`, and the full service requirement. `total` may be `None`; then simulate the remaining service time given the elapsed time. If it is given, use it. A customer whose `total − elapsed` is 0 departs at `t_start`
  - `today`: everything recorded since the start of the day up to `t_start`: `clock` = `{day, period, minutes}` with the minutes since the day began; `arrivals` = `[time, type]`; `starts` = `[time, type, agent, wait]`; `completions` = `[time, type, agent, service time]`; `hangups` = `[time, type, wait]`; `agents` = for each agent `{last, free_since}`, the type of the last customer it took and when it became free, `None` while busy. Lists are oldest first, all empty at the start of a day; times are in minutes from the period start, negative if before it. It is given, you do not return it: if a rule depends on what happened earlier in the day, use it and add what happens after `t_start` in your own variables. Do not change it
  - `ids` (optional): `{'queue': [id, ...], 'servers': [id_or_None, ...]}`, the customer ids of the waiting customers and of the customers in service. If it is missing, use the ids of `events.csv`: −1, −2, … for the queue, earliest first, and −100, −101, −102 for the agents' customers
- `period`: period of the day, 0–15
- `fixed`: `{'arrivals_premium': list or None, 'arrivals_standard': list or None, 'service': list or None, 'patience': dict or None}`
  - `arrivals_premium`, `arrivals_standard` given: the arrival times of that type in the **whole** period, in minutes from the period start. Use exactly these times instead of simulating that type's arrivals; arrivals before `t_start` are already in `state` and must be skipped. When both lists are given, the customer id of an arrival is its position among all arrivals of the period in order of time (0, 1, 2, …, a Premium first if two are at the same time), as in `events.csv`
  - `service` given: service requirements, in order, for the customers who **start** service at or after `t_start` (either type); if they run out, simulate further ones
  - `patience` given: `{'P': [...], 'S': [...]}`, for the arrivals of each type in the **whole** period, in order of arrival: the patience of each (a number), or `None` if that customer does not hang up. Patience of arrivals before `t_start` is skipped, as for arrival times; if a list runs out, simulate further ones. The patience of customers already waiting is in `state`
  - `None`: simulate that input from your fitted model. If any arrivals are simulated, arrivals from `t_start` on are numbered 0, 1, 2, … in order of time
- `rng`: a `numpy.random.Generator`. Use it for **all** randomness
- `t_start`, `t_stop`: simulate from `t_start` and process every event at a time `t` with `t_start ≤ t < t_stop`. Events exactly at `t_start` are processed; events at `t_stop` or later are not. The defaults simulate the whole period
- `y1` to `y4` are computed over `[t_start, t_stop)`, from the customers who start service or hang up in that window
- `record=True`: also return
  - `'events'`: a list of every event processed, in processing order, each as a tuple `(time, event, customer, agent, type)` with `event` one of `'arrive'`, `'start'`, `'depart'`, `'hangup'`, `customer` the customer id, `agent` 1, 2 or 3 for `'start'` and `'depart'` and `None` otherwise, and `type` `'P'` or `'S'`. Times are relative to the period start, as in `events.csv`
  - `'state'`: the state at `t_stop` (after every event before `t_stop`), in the same format as the input `state` including `'ids'` but without `'today'` and without `'patience'`, with the queue in order of arrival, `elapsed` measured up to `t_stop` and `total` filled in for every customer in service

The simulator must not read files at call time beyond what it loads once at import (for example `sim/params.json`). It must not read `data/` at call time.

## How you will work

You work in rounds. When you have a version ready, end your message with a line `READY FOR REVIEW` and a short summary of what you built or changed.

After each `READY FOR REVIEW`, your simulator is tested. **The results go to the collector, not to you.** The collector decides whether the System description needs to change. When it has changed, you will be asked to build again; read this file from disk and update your model to match the new description.
