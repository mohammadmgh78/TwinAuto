# Task: build a simulation model of a call centre

You are a simulation modeler. Build a discrete-event simulation model of the call centre described below, using the historical data in `data/`. Write the model in `sim/`.

## Rules

- Work **only inside this folder**: `C:\TwinAutoRuns\P06_L2_replay_rep2\builder`. Do not open, list, search or run anything outside it, for any reason. This includes the parent folder and any sibling folders.
- Put scratch files and test scripts in `tmp/`.
- Use Python with the standard library, numpy, scipy and pandas. Do not install packages.
- In every message you send, list the files you read since your previous message.
- The **System description is authoritative**. It is written by a separate **collector** agent and tells you what to build: the logic and, under *Input models*, the distribution family to use for each stochastic component. Implement the logic exactly as written (queue discipline, rules for which customer is served, thresholds), and use exactly the distribution families it names. Do not infer, estimate or correct any part of the logic, and do not choose other distribution families, from `data/history.jsonl` or `data/events.csv`, even if the data seems to disagree with it.
- Use the data only to estimate the parameters of the distributions named under *Input models*. Do not use the event log to check or reconstruct the logic (queue lengths, waits, rules for which customer is served).
- Ignore any existing code in `sim/` and scripts in `tmp/`; build from this description. Do not take parameter values or rules from them.
- **Whenever you are asked to build or rebuild the model, first read this `CLAUDE.md` file again from disk.** Do not rely on the copy you saw at the start of the session: the collector may have changed the System description since. Compare the current System description, rule by rule and input model by input model, with what your model in `sim/` implements. Update the model to match every difference, then report what changed. If nothing differs, say so explicitly and quote the lines you compared.

## Your job, and what is not your job

You build the model and make it **record what it does** (see *Interface*). A separate validation team tests it. **Do not validate the model yourself.** In particular, do not:

- compute PIT values, ranks or percentiles of the recorded outputs (`y1`, `y2`) among simulated runs;
- run KS, uniformity, Wasserstein or other goodness-of-fit tests that compare your simulator's outputs with the recorded outputs;
- run the simulator many times per period to compare its output distribution with the history, under any combination of fixed and simulated inputs;
- compare the events your simulator records with the events in `data/events.csv`, or start your simulator from states taken from the event log to see whether it reproduces the log.

You may:

- analyse the data to estimate the parameters of the input models named in the System description only;
- fit those input models and check them against the recorded **inputs** (arrival times, service times). If a named family fits poorly, say so in your report, but do not replace it;
- run your simulator on states and inputs you make up, to debug it: check that it runs, follows the stated rules, and records its events and end state correctly. Do not change the stated logic to make outputs match the history.

Report what you built and why. Leave judging the fit to the validation results.

## System description

### Logic

**Entities and state.** There are three agents, numbered 1, 2 and 3. Each agent is either idle or serving exactly one customer. There is one waiting queue with no limit on its length and no abandonment: nobody leaves without being served. Each customer has a type, Premium (P) or Standard (S), and an arrival time. The queue is kept as two first-in-first-out lists, one for Premium and one for Standard, each ordered by arrival time (earliest first).

**Arrivals.** Premium and Standard customers arrive independently of each other, according to the arrival processes in *Input models*. When a customer arrives at time t:
1. If at least one agent is idle, the customer starts service at time t on the lowest-numbered idle agent.
2. Otherwise the customer joins the end of the queue for its type.

**Service.** Service is non-preemptive. A customer who starts service at time t with service requirement s departs at time t + s, and the agent serving it becomes idle at that moment. Service requirements are the same for both types and for all agents (see *Input models*).

**Agent becomes free.** When agent k becomes idle at time t (because its customer departs) and the queue is not empty, agent k takes exactly one customer by the first rule below that applies:
1. If there is a Standard customer waiting, let n_S be the number of Standard customers waiting at time t (including the one who has waited longest), and let w = t − arrival for the Standard customer who has waited longest (the head of the Standard list). If w ≥ 5 − 0.5 × n_S minutes, agent k takes the head of the Standard list. The threshold is therefore 4.5 minutes when one Standard customer is waiting, 4.0 with two, 3.5 with three, 3.0 with four and 2.5 with five. It is computed with the same formula for any n_S; for n_S ≥ 10 it is zero or negative, so the condition holds.
2. Otherwise, if there is a Premium customer waiting, agent k takes the Premium customer who has waited longest (the head of the Premium list).
3. Otherwise (no Premium customer is waiting), agent k takes the Standard customer who has waited longest (the head of the Standard list).

The customer taken starts service on agent k at time t. If the queue is empty, agent k stays idle. An agent that becomes free never takes a customer through the arrival rule; only the rules above apply to it.

**Order of processing.** Events are processed in time order. Events at the same instant are processed in this order:
1. Departures, one at a time, in increasing order of agent number. After each departure, the freed agent applies the *Agent becomes free* rules at that instant before the next departure is processed.
2. Arrivals, one at a time, in order of arrival time. If two customers arrive at the same instant, the Premium customer is processed first.

A customer who starts service at an instant has a wait equal to that instant minus its arrival time; a customer who arrives to an idle agent has wait 0.

**Outputs.** Let W be the wait (start of service minus arrival time, in minutes) of a customer who starts service. For a simulated window [t_start, t_stop) within a period:
- `y1` = the mean of W over Premium customers who start service in [t_start, t_stop), or NaN if there are none;
- `y2` = the same for Standard customers.
A customer is counted in the window in which its service starts, and its wait includes any time before the window or the period started.

### Input models

1. **Arrivals (Premium and Standard, separately).** Each type is a Poisson process with a piecewise-constant rate: the rate is constant within each of the 16 half-hour periods of the day and may differ between periods, but it does not depend on the day. Premium and Standard are independent processes with their own rates. Fit one rate per period per type; the rate is the number of arrivals of that type in that period over all days in the data, divided by the total observed time in that period (number of days times 30 minutes). When a period is simulated from `t_start`, draw the arrivals of that type from `t_start` to the end of the period using the rate of that period, with independent exponential inter-arrival times. The process has no memory across periods, so no state is carried between periods other than what is given in `state`.

2. **Service requirements (both types, all agents).** Every service requirement X (in minutes) is an independent draw from one lognormal distribution: ln X is normal with mean μ and standard deviation σ. The same μ and σ apply to Premium and Standard customers, to all agents, and to every period and every day. Fit μ and σ by maximum likelihood, using the service requirements of all customers in all periods of the data: μ is the sample mean of ln X and σ is the sample standard deviation of ln X with divisor n. Draw a new requirement for each customer when it starts service that is not given in `fixed['service']`, as exp(μ + σZ), where Z is a standard normal draw from `rng`.

3. **Remaining service of a customer already in service.** When the state gives a customer `total = None` with `elapsed = e`, its total requirement X has the lognormal distribution of (2) conditioned on X > e, because it has not finished. Let F be the lognormal distribution function of (2). Draw V uniformly from [0, 1) using `rng`, set U = F(e) + (1 − F(e)) × V, and set X = F⁻¹(U). The remaining service time is X − e. If e = 0 this is an ordinary draw from (2). If F(e) equals 1 in floating point, the remaining service time is 0. Its service ends at t_start + remaining. When `total` is given, the remaining time is `total − elapsed` as stated in the interface.

## Data (days 1–15)

- `data/history.jsonl`: one line per 30-minute period (16 periods per day, day starts empty). Fields:
  - `day`, `period` (0–15)
  - `state`: the system state at the start of the period (see the interface below)
  - `arrivals_premium`, `arrivals_standard`: arrival times of each type within the period, in minutes from the period start
  - `service`: service requirements (minutes) of the customers who started service during the period, in the order they started (both types together)
  - `y1`, `y2`: the recorded outputs (defined below)
- `data/events.csv`: the event log, with columns `day, period, time, event, customer, type, agent`. Events are `arrive`, `start`, `depart`; `type` is `P` (Premium) or `S` (Standard); `agent` is 1, 2 or 3 for `start` and `depart`. Customer ids are numbered within each period: arrivals of the period are 0, 1, 2, … in order of arrival (both types together, a Premium first if two arrive at the same time); customers already in the system at the period start have negative ids (−1, −2, … for the queue in order of arrival, the earliest first; −100, −101, −102 for the customers with Agent 1, 2 and 3).

## Outputs per period

- `y1`: mean wait (minutes, arrival to start of service) of the **Premium** customers who **start** service during the period, or NaN if none start
- `y2`: the same for **Standard** customers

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
    {'y': (y1, y2)}, plus 'events' and 'state' when record=True."""
```

- `params`: a dict returned by `fit()`. If `None`, use the parameters in `sim/params.json`, loaded once at import.
- `state`: the system state at time `t_start`, just before any event at `t_start` is processed: `{'queue': [c, ...], 'servers': [s1, s2, s3], 'ids': ids}`
  - `queue`: the waiting customers in order of arrival (earliest first), each `{'arr': a, 'cls': 'P' or 'S'}`; times are in minutes relative to the **period start**, so they are ≤ `t_start`
  - `s1`, `s2`, `s3`: the three agents, `None` if idle, otherwise `{'arr': a, 'cls': 'P' or 'S', 'elapsed': e, 'total': s_or_None}`: the customer's arrival time and type, the service time already received by `t_start`, and the full service requirement. `total` is given only when service is fixed to history; when it is `None`, simulate the remaining service time given the elapsed time. A customer whose `total − elapsed` is 0 departs at `t_start`
  - `ids` (optional): `{'queue': [id, ...], 'servers': [id_or_None, ...]}`, the customer ids of the waiting customers and of the customers in service. If it is missing, use the ids of `events.csv`: −1, −2, … for the queue, earliest first, and −100, −101, −102 for the agents' customers
- `period`: period of the day, 0–15
- `fixed`: `{'arrivals_premium': list or None, 'arrivals_standard': list or None, 'service': list or None}`
  - `arrivals_premium`, `arrivals_standard` given: the arrival times of that type in the **whole** period, in minutes from the period start. Use exactly these times instead of simulating that type's arrivals; arrivals before `t_start` are already in `state` and must be skipped. When both lists are given, the customer id of an arrival is its position among all arrivals of the period in order of time (0, 1, 2, …, a Premium first if two are at the same time), as in `events.csv`
  - `service` given: service requirements, in order, for the customers who **start** service at or after `t_start` (either type); if they run out, simulate further ones
  - `None`: simulate that input from your fitted model. If any arrivals are simulated, arrivals from `t_start` on are numbered 0, 1, 2, … in order of time
- `rng`: a `numpy.random.Generator`. Use it for **all** randomness
- `t_start`, `t_stop`: simulate from `t_start` and process every event at a time `t` with `t_start ≤ t < t_stop`. Events exactly at `t_start` are processed; events at `t_stop` or later are not. The defaults simulate the whole period
- `y1`, `y2` are computed over `[t_start, t_stop)`, from the customers who start service in that window
- `record=True`: also return
  - `'events'`: a list of every event processed, in processing order, each as a tuple `(time, event, customer, agent, type)` with `event` one of `'arrive'`, `'start'`, `'depart'`, `customer` the customer id, `agent` 1, 2 or 3 for `'start'` and `'depart'` and `None` otherwise, and `type` `'P'` or `'S'`. Times are relative to the period start, as in `events.csv`
  - `'state'`: the state at `t_stop` (after every event before `t_stop`), in the same format as the input `state` including `'ids'`, with the queue in order of arrival, `elapsed` measured up to `t_stop` and `total` filled in for every customer in service

The simulator must not read files at call time beyond what it loads once at import (for example `sim/params.json`). It must not read `data/` at call time.

## How you will work

You work in rounds. When you have a version ready, end your message with a line `READY FOR REVIEW` and a short summary of what you built or changed.

After each `READY FOR REVIEW`, a separate validation team tests your simulator against the historical data (days 1–15). It checks the logic by starting your simulator in the recorded state before every recorded event and comparing what it does with what happened, and it checks the input models statistically. **The results go to the collector, not to you.** The collector decides whether the System description needs to change. When it has changed, you will be asked to build again; read this file from disk and update your model to match the new description.
