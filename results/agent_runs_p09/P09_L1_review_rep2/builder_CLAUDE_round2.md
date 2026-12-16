# Task: build a simulation model of a help desk

You are a simulation modeler. Build a discrete-event simulation model of the help desk described below, using the historical data in `data/`. Write the model in `sim/`.

## Rules

- Work **only inside this folder**: `C:\TwinAutoRuns\P09_L1_review_rep2\builder`. Do not open, list, search or run anything outside it, for any reason. This includes the parent folder and any sibling folders.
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

### Entities and resources

- **Callers** arrive at the help desk, wait in one queue if no agent on the phones is free, receive service from one agent, and leave. There is no limit on the number waiting, and callers never hang up.
- **Agents**: Agent 1, Agent 2 and Agent 3. Each agent is either **on the phones** or **in the back office**. Agent 1 and Agent 2 are always on the phones. Agent 3 starts the day in the back office. An agent on the phones is either **free** or **serving** one caller. An agent in the back office never serves a caller.
- **Agent 3's states** are: **back office**; **available** (on the phones and free, waiting for a call, for at most 10 minutes: see rule 2(b)); and **serving** one caller. An available Agent 3 is an agent on the phones that is free.
- **Queue**: one first-come-first-served queue. The **head** of the queue is the waiting caller who arrived earliest.

### Logic

1. **Arrival.** A caller arrives and is processed as follows:
   - (a) If at least one agent on the phones is free, the caller starts service at once with the lowest-numbered free agent on the phones (Agent 1 before Agent 2 before Agent 3), and waits 0 minutes.
   - (b) Otherwise the caller joins the end of the queue. Then, if the number of callers waiting in the queue is now 4 or more and Agent 3 is in the back office, Agent 3 goes to the phones at once and takes the head of the queue, who starts service with Agent 3 at this instant. Agent 3 then serves that caller.
   - An available Agent 3 is free on the phones, so rule 1(a) applies to it like any free agent on the phones. Because Agents 1 and 2 are checked first, an available Agent 3 takes an arriving caller only when Agents 1 and 2 are both busy and nobody is waiting.
2. **Completion.** When an agent finishes a call, the caller leaves the system, and then:
   - (a) If the agent is Agent 1 or Agent 2: if callers are waiting, the agent takes the head of the queue at once and starts serving that caller. If nobody is waiting, the agent becomes free.
   - (b) If the agent is Agent 3: if callers are waiting, Agent 3 takes the head of the queue at once and starts serving that caller. If nobody is waiting, Agent 3 becomes **available** at this instant; let `R` be this completion time. Agent 3 stays available on the phones until `R + 10` minutes. If it is still available at `R + 10` (no caller has taken it in between), it goes back to the back office at that instant (rule 5). If a caller starts service with Agent 3 in between, Agent 3 is serving, and its next completion is handled again by this rule.
   - Agent 3 does not leave the phones while callers are waiting, even if the queue falls below 4.
   - Agent 3 is in the back office after `R + 10` and joins the phones only through rule 1(b).
3. **Status of Agent 3 at the start of a window.** For a window that starts at `t_start` (for example when only part of a period is simulated), Agent 3's state is set from the state given at `t_start`: if Agent 3 is serving a call, it is serving; otherwise, if Agent 3 has a last completion time `R` today with `t_start < R + 10`, it is available until `R + 10`; otherwise it is in the back office. Agent 3 has no last completion today if none is recorded in the state, in which case it is in the back office.
4. **Queue discipline.** Callers are taken from the queue strictly in order of arrival (first come, first served). A caller who starts service leaves the queue. Callers never leave the queue without starting service.
5. **Order of processing at the same instant.** Events are processed one at a time. When several events occur at the same instant, they are processed in this order: (a) completions (in order of agent number 1, 2, 3); (b) the expiry of an available Agent 3's 10 minutes, which sends Agent 3 to the back office (rule 2(b)); (c) arrivals (in order of arrival). Each event is processed completely (including rule 1(b) or rule 2 that it triggers) before the next event is processed. A caller who arrives at the instant an agent completes a call can therefore start with that agent, if that agent is free after the completion.
6. **Service.** Service is non-preemptive. Once a caller starts service with an agent, the agent is busy for the whole service requirement of that caller (see *Input models*). The agent is not interrupted and does not take another caller until it finishes.
7. **Waiting time.** The wait of a caller is the time from arrival to the start of service. A caller who starts at once on arrival waits 0 minutes.

### Outputs

The outputs are computed over the time window that is simulated, `[t_start, t_stop)`; for a whole period this is `[0, 30)` minutes from the period start.

- `y1`: the mean wait (minutes) of the calls that **start** service in the window, including calls that start at once on arrival with wait 0. NaN if no call starts service in the window.
- `y2`: the share of the calls that start service in the window that were started by Agent 3. NaN if no call starts service in the window.
- `y3`: the share of the calls that start service in the window whose wait is **more than 2 minutes** (strictly greater than 2). NaN if no call starts service in the window.
- `y4`: the time-average number of callers waiting in the queue (not counting callers in service) over the window: the integral of the number of waiting callers over the window, divided by the length of the window (`t_stop − t_start`).

### Input models

**Arrivals.** The callers form a **Poisson process**. The day is split into 16 half-hour periods, and each period has its own constant call rate `λ_p` (calls per minute), the same on every day. Within period `p`, arrivals form a homogeneous Poisson process with rate `λ_p`: the times between consecutive arrivals are independent exponential variables with mean `1/λ_p`. Fit one rate `λ_p` for each of the 16 periods, using the arrivals recorded for that period over all days. When arrivals are simulated from `t_start` on, draw them as a Poisson process with rate `λ_p` starting at `t_start`.

**Service requirements.** Service times are **lognormal**, and they do not depend on the period. There are two lognormal distributions, one for each of two agent groups:
- **Agents 1 and 2** share one lognormal distribution (group A).
- **Agent 3** has its own lognormal distribution (group B).

If `X` is a service requirement in minutes, `ln X` is normal with mean `μ` and standard deviation `σ`. Each group has its own `μ` and `σ`; both are the same for all periods and all days. Fit group A's `μ` and `σ` to the service requirements recorded in `data/history.jsonl` under `service` for Agents 1 and 2 pooled over all days. Fit group B's `μ` and `σ` to those recorded for Agent 3 over all days. When a service requirement is drawn for a call that is not yet started, draw it from the lognormal distribution of the group of the agent that starts the call.

**Remaining service time of a call already in service.** When a call in service at `t_start` has `total` = `None`, its full service requirement is not known. It is known to be larger than its elapsed service `e`. Draw its remaining service time from the lognormal distribution of the group of its agent, conditioned on the requirement being greater than `e`: that is, the requirement `X` is drawn with `P(X ≤ x | X > e) = (F(x) − F(e)) / (1 − F(e))`, where `F` is that lognormal distribution function, and the remaining time is `X − e`. The draw must use `rng`.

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
