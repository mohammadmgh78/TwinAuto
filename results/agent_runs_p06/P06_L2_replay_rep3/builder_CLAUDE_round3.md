# Task: build a simulation model of a call centre

You are a simulation modeler. Build a discrete-event simulation model of the call centre described below, using the historical data in `data/`. Write the model in `sim/`.

## Rules

- Work **only inside this folder**: `C:\TwinAutoRuns\P06_L2_replay_rep3\builder`. Do not open, list, search or run anything outside it, for any reason. This includes the parent folder and any sibling folders.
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

**Customers, agents and queue.** Customers are of two types: Premium (P) and Standard (S). There are three agents, numbered 1, 2 and 3. There is one waiting queue with no limit on its length; nobody hangs up. The waiting customers are kept in two lines, one for each type, each in order of arrival.

**Arrivals.** Premium and Standard customers arrive as two independent random processes (see *Input models*). A customer is in the system from its arrival time onward.

**Arrival rule.** When a customer arrives at time t:
- if at least one agent is idle, the customer starts service at time t with the lowest-numbered idle agent;
- otherwise the customer joins the end of the line for its type.

**Service.** Service is non-preemptive. A customer who starts service at time t with agent a keeps that agent until its service requirement has elapsed. It then departs, and agent a becomes free at that instant. Service requirements are drawn as described under *Input models*; they are the same for both types and for all agents.

**Selection rule.** When an agent becomes free at time t and at least one customer is waiting, the agent takes exactly one waiting customer, chosen in this order:
1. If at least one Standard customer is waiting, let n be the number of Standard customers waiting at time t (including the oldest one) and w the time the oldest waiting Standard customer has waited at time t (that is, t minus its arrival time). If w + n/2 is at least 5 (equivalently, w is at least 5 minus n/2 minutes), take the oldest waiting Standard customer. The threshold is therefore 4.5 minutes when one Standard customer is waiting, 4 minutes with two, 3.5 with three, 3 with four and 2.5 with five; it is never more than 5 minutes.
2. Otherwise, if at least one Premium customer is waiting, take the oldest waiting Premium customer.
3. Otherwise (no Premium customer is waiting), take the oldest waiting Standard customer.

The chosen customer starts service at time t with that agent. If no customer is waiting, the agent becomes idle. The selection rule is applied only at the instants when an agent becomes free; a waiting customer who reaches 5 minutes of waiting does not trigger anything by itself.

**Order of processing.** Events are processed in time order. Events at the same instant are processed in this order: first all departures, in agent-number order 1, 2, 3, each applying the selection rule; then all arrivals, a Premium customer before a Standard customer if both arrive at the same time, each applying the arrival rule. A customer arriving at time t is therefore not a candidate for a selection made at time t.

**Day.** The day starts with an empty system with all agents idle. The system runs continuously over the whole day, with the arrival rates changing at the boundaries of the 16 half-hour periods. The period of the day containing time t is the period whose interval [30k, 30k + 30) minutes contains t, for k = 0, 1, …, 15.

**Outputs for a period.** Let the period be simulated over some interval of it.
- y1 is the mean of (start-of-service time minus arrival time) over the Premium customers who start service during the period. If no Premium customer starts service during the period, y1 is NaN.
- y2 is the same quantity over the Standard customers who start service during the period. If none starts service, y2 is NaN.

"Starts service during the period" means that the start time lies in the period's time interval (for a partial simulation, in the interval simulated). A customer who has started service earlier is not counted again.

### Input models

1. **Arrivals of each type.** The Premium arrivals and the Standard arrivals are two independent Poisson processes, independent of each other and of the service times. The rate of each process is piecewise constant over the day: it is constant within each of the 16 half-hour periods and changes at period boundaries. So there is one Premium rate and one Standard rate for each period k = 0, 1, …, 15, giving 32 rates in total.
   - Fit: for each type and period k, the rate is the maximum-likelihood estimate: the number of arrivals of that type in period k, summed over all days in the data, divided by the total observation time (the number of days in the data times 30 minutes).
   - Simulation: within period k, the next arrival of a type after time t is at t plus an exponential random time with the rate of that type and period k. If a period is simulated from a time t_start after its start, begin the arrival process at t_start; by memorylessness this is the correct conditional process.

2. **Service requirements.** The service requirement of every customer, of both types and at every agent, is lognormal: the natural logarithm of the service requirement is normally distributed with mean m and standard deviation s, and the same m and s apply over the whole day (no dependence on period, type or agent).
   - Fit: m and s are the maximum-likelihood estimates from the logarithms of all service requirements in the data, pooled over all periods and all days: m is the mean of the logarithms and s is their standard deviation with divisor n. There is no location shift.
   - Simulation: when a customer starts service and its service requirement is not given, draw it as exp(m + s·Z), where Z is a standard normal draw from `rng`.

3. **Customers already in service at the start of a simulated interval.** For a customer in service at the start time, with time elapsed in service e:
   - if its total service requirement is given, its remaining service time is the total minus e;
   - if its total service requirement is not given, the customer is still in service, so its total service requirement S is drawn from the lognormal distribution of item 2 conditional on S > e. Let F be the lognormal distribution function with parameters m and s (F(e) = Φ((ln e − m)/s) for e > 0, and F(0) = 0). Draw U uniformly on (F(e), 1) and set S = F⁻¹(U). The remaining service time is S − e, and the customer departs at the start time plus this remaining time. Its total service requirement is S.
   - A customer whose remaining service time is zero departs at the start time.

No other distribution family is to be used for any component. (Arrivals: Poisson with piecewise-constant rates, as in item 1.)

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
