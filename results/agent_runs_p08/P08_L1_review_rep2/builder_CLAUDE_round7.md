# Task: build a simulation model of a call centre

You are a simulation modeler. Build a discrete-event simulation model of the call centre described below, using the historical data in `data/`. Write the model in `sim/`.

## Rules

- Work **only inside this folder**: `C:\TwinAutoRuns\P08_L1_review_rep2\builder`. Do not open, list, search or run anything outside it, for any reason. This includes the parent folder and any sibling folders.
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

### Entities and state

- Customers are of two types: Premium (`P`) and Standard (`S`). Each customer has an arrival time, a type, and a patience (see *Input models*).
- There are three agents, numbered 1, 2 and 3. Each agent is either idle or serving exactly one customer.
- There is one waiting queue. It has no limit on the number of customers. A customer's wait is the time from its arrival to its start of service, or, while it is still waiting, the time since its arrival.

### Arrivals

- A customer who calls when at least one agent is idle starts service at once, with the lowest-numbered idle agent. Its wait is 0.
- A customer who calls when all three agents are busy joins the end of the queue.
- If a Premium and a Standard customer call at the same instant, the Premium customer is processed first.

### Patience

- A customer who joins the queue hangs up at the instant its wait reaches its patience, unless it starts service first. It leaves the queue at that instant and does not call again.
- A customer in service is never interrupted (service is non-preemptive).

### Service

- Service of a customer starts at the instant it is taken by an agent, and lasts its service requirement (see *Input models*). The customer departs at the end of its service, and the agent becomes free at that instant.

### Which customer an agent takes

When an agent becomes free and the queue is not empty, the agent takes one customer from the queue, by these rules checked in this order. The wait of a waiting customer is the time since its arrival at the instant the agent becomes free.

1. If the Standard customer who has waited longest has waited at least 5 minutes, the agent takes that Standard customer.
2. Otherwise, if the Standard customer who has waited longest has waited at least 2 minutes and at least one Premium customer is in the queue, the agent takes that Standard customer with probability `p`, and otherwise continues with rule 3. `p` is `p_E` if the decision is in period 0, 1 or 2 of the day; otherwise `p` is `p_S` if the most recent queue customer before this decision (see *Input models*) was Standard, and `p_P` otherwise, including when there is no earlier queue customer today. One random draw from `rng` is made each time this rule applies.
3. Otherwise, if there is at least one Premium customer in the queue, the agent takes the Premium customer who has waited longest (the earliest arrival among the waiting Premium customers).
4. Otherwise, the agent takes the Standard customer who has waited longest.

Where a rule says "the Standard customer who has waited longest" or "the Premium customer who has waited longest", it means the earliest arrival among the waiting customers of that type.

The customer taken leaves the queue and starts service at that instant with that agent. If the queue is empty when the agent becomes free, the agent stays idle until a customer starts service with it.

### Order of processing at the same instant

When several things happen at the same instant, they are processed in this order:

1. Hang-ups of customers whose patience is reached at that instant.
2. Departures, in order of agent number (1, then 2, then 3). Each freed agent takes a customer from the queue by the rules above before the next agent is processed.
3. Arrivals, in order of time, with a Premium customer before a Standard customer if both call at the same instant. Each arrival is handled by the *Arrivals* rules.

### Outputs

Outputs are computed over the window `[t_start, t_stop)` of the period, from the customers who start service or hang up in that window.

- `y1`: mean wait (time from arrival to start of service) of the Premium customers who start service in the window, or NaN if none start.
- `y2`: the same for Standard customers.
- `y3`: among the Premium customers who leave the queue in the window (by starting service, including at once on arrival with wait 0, or by hanging up), the share who hang up, or NaN if none leave the queue.
- `y4`: the same for Standard customers.

### Input models

- **Arrivals:** for each type separately, customers call according to a Poisson process. The rate is constant within each of the 16 half-hour periods of the day and differs by type and by period; the two types are independent. Family: Poisson process with a piecewise-constant rate by period, one rate per type and period. Fit one rate per type and per period. In simulation, draw arrivals within a period from this rate, starting from `t_start`.
- **Patience:** each customer's patience is drawn when it calls, independently of all other customers, from a Weibull distribution that depends only on the customer's type (Premium or Standard) and is the same in all periods. Family: Weibull, with one shape and one scale for each type. Fit one shape and one scale for Premium customers and one shape and one scale for Standard customers, each from that type's data only. For a customer already waiting, with a wait `w` at `t_start`, draw its patience from the Weibull distribution of its type, conditioned on exceeding `w`; the customer then hangs up when its wait reaches that patience.
- **Standard-first probabilities `p_E`, `p_S` and `p_P`** (used in rule 2 of *Which customer an agent takes*): Bernoulli, the same on all days. Family: Bernoulli with three probabilities. Definitions used for the fit and in simulation:
  - A *queue customer* is a customer who starts service after waiting (wait greater than 0). A customer who starts service on arrival is not a queue customer.
  - A *band decision* is a time at which an agent takes a customer from the queue while at least one Premium customer is waiting and the longest-waiting Standard customer has waited at least 2 minutes and less than 5 minutes. Count every such decision, whichever customer is taken.
  - The *previous queue customer* of a decision is the most recent queue customer that started service earlier on the same day, in any period and with any agent. Every queue start counts for this, including those made by rules 1, 3 and 4, not only band decisions. It is `S` or `P`, or none if there is no earlier queue customer that day.
  - Fit `p_E` as the fraction of the band decisions in periods 0, 1 and 2 in which the Standard customer was taken.
  - Fit `p_S` as the fraction of the band decisions in periods 3 to 15 whose previous queue customer is `S` in which the Standard customer was taken. Fit `p_P` the same way for band decisions in periods 3 to 15 whose previous queue customer is `P`.
  - `p_E`, `p_S` and `p_P` are each a conditional fraction for their own group of decisions. They are not the overall share of Standard-first decisions, and a decision is counted only in the group that matches its period and previous queue customer.
  - In simulation, the previous queue customer is found from `today` (the entries of `starts` with a wait greater than 0) and then updated by each queue customer that starts service after `t_start`. Example: on one day the queue customers start in this order: a Premium customer in period 2 at minute 10, then a Standard customer in period 3 at minute 4. A band decision in period 3 at minute 9 has previous queue customer `S`. A band decision in period 2 at minute 20 has previous queue customer `P`, and the period-2 rule `p_E` applies to it instead of `p_P`.
- **Service:** each service requirement is drawn when the customer starts service, independently of all other customers, from one lognormal distribution used for both types and for all three agents, and for all periods. Family: lognormal, with one log-mean and one log-standard-deviation. Fit those two parameters. For a customer already in service with elapsed service `e` at `t_start` whose total requirement is not given, draw its total requirement from the lognormal distribution conditioned on exceeding `e`; the customer departs when its elapsed service reaches that total.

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
