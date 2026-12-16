# Task: build a simulation model of a help desk

You are a simulation modeler. Build a discrete-event simulation model of the help desk described below, using the historical data in `data/`. Write the model in `sim/`.

## Rules

- Work **only inside this folder**: `C:\TwinAutoRuns\P01N_L1_review_rep2\builder`. Do not open, list, search or run anything outside it, for any reason. This includes the parent folder and any sibling folders.
- Put scratch files and test scripts in `tmp/`.
- Use Python with the standard library, numpy, scipy and pandas. Do not install packages.
- In every message you send, list the files you read since your previous message.
- The **System description is authoritative**. It is written by a separate **collector** agent and tells you what to build: the logic and, under *Input models*, the distribution family to use for each stochastic component. Implement the logic exactly as written (capacity, queue discipline, server rules, thresholds), and use exactly the distribution families it names. Do not infer, estimate or correct any part of the logic, and do not choose other distribution families, from `data/history.jsonl` or `data/events.csv`, even if the data seems to disagree with it.
- Use the data only to estimate the parameters of the distributions named under *Input models*. Do not use the event log to check or reconstruct the logic (queue lengths, server start rules, balking rules).
- Ignore any existing code in `sim/` and scripts in `tmp/`; build from this description. Do not take parameter values or rules from them.
- **Whenever you are asked to build or rebuild the model, first read this `CLAUDE.md` file again from disk.** Do not rely on the copy you saw at the start of the session: the collector may have changed the System description since. Compare the current System description, rule by rule and input model by input model, with what your model in `sim/` implements. Update the model to match every difference, then report what changed. If nothing differs, say so explicitly and quote the lines you compared.

## Your job, and what is not your job

You build the model and make it **record what it does** (see *Interface*). A separate validation team tests it. **Do not validate the model yourself.** In particular, do not:

- compute PIT values, ranks or percentiles of the recorded outputs (`y1`, `y2`, `n_balk`) among simulated runs;
- run KS, uniformity, Wasserstein or other goodness-of-fit tests that compare your simulator's outputs with the recorded outputs;
- run the simulator many times per period to compare its output distribution with the history, under any combination of fixed and simulated inputs;
- compare the events your simulator records with the events in `data/events.csv`, or start your simulator from states taken from the event log to see whether it reproduces the log.

You may:

- analyse the data to estimate the parameters of the input models named in the System description only;
- fit those input models and check them against the recorded **inputs** (arrival times, service times). If a named family fits poorly, say so in your report, but do not replace it;
- run your simulator on states and inputs you make up, to debug it: check that it runs, follows the stated rules, and records its events and end state correctly. Do not change the stated logic to make outputs match the history.

Report what you built and why. Leave judging the fit to the validation results.

## System description

The help desk has two servers, Server 1 and Server 2, and one first-come-first-served queue. Times are in minutes measured from the start of the period (0 to 30). Period p (0 to 15) has its own arrival rate (see Input models).

**Capacity and balking.** At most 8 customers can be in the system at any time. The count includes the waiting customers (in the queue) and the customers being served by either server. A customer who arrives when 8 customers are in the system balks: it leaves at once, never joins the queue, and is counted in n_balk. A balking customer produces a balk event and no arrive event.

**Servers and service.** Each server serves one customer at a time. Service is non-preemptive: once a server starts a customer, it serves that customer until the service requirement is complete. Then the customer departs and the server becomes free. Both servers have the same service-time distribution (see Input models). The service requirement is the time from the start of service to the departure.

**Queue.** There is one queue, served first come, first served. Waiting customers are the customers in the queue; customers in service are not waiting.

**Dispatch rules.**
- Server 1 rule: whenever Server 1 is free and the queue is not empty, Server 1 takes the customer at the front of the queue and starts its service at that instant.
- Server 2 rule: Server 2 starts serving the customer at the front of the queue only if Server 2 is free and at least 3 customers are waiting at that moment. This check is made only at two moments: when Server 2 becomes free (a service completion at Server 2), and whenever a customer joins the queue (the joining customer is counted). If the check fails, Server 2 stays idle. Server 2 does not start a customer at any other moment.
- Order between the two rules: after each event, apply the Server 1 rule first. The Server 2 rule then counts the customers still waiting after Server 1 has taken its customer.

**Order of processing at the same instant.** Process events in time order. At one instant, first process all departures at that instant (Server 1's before Server 2's), applying the dispatch rules after each one. Then process all arrivals at that instant in order of customer id. For each arrival: if 8 customers are in the system, the customer balks; otherwise it joins the end of the queue. Apply the dispatch rules after each arrival that joins the queue.

**Simulation window.** The given state is the state just before any event at t_start. Apply no dispatch rule to it before the first event. Process, in time order, every event at a time t with t_start ≤ t < t_stop. Events at t_stop or later are not processed. Events at t_start are processed in the order above.

**Customers and their events.** A customer in service departs at the instant its service received equals its service requirement. A customer whose requirement minus elapsed service is 0 at t_start departs at t_start. Every processed arrival that does not balk produces an arrive event at its arrival time; a balk produces a balk event. Every start of service produces a start event (with the server number), and every departure a depart event (with the server number). Customers already in the given state keep their given arrival time, which may be before t_start.

**Customer ids.** If the input state has no ids, the ids are: −1, −2, … for the waiting customers, front first; −100 for the customer in Server 1; −101 for the customer in Server 2. Arrivals inside the window get the ids given by the arrival input below. Each customer keeps its id for its whole stay.

**Fixed inputs.**
- Fixed arrivals: if the arrival list is given, it is the list of all arrival times of the period. Arrival times before t_start are skipped, because those customers are already in the given state. Arrivals with t_start ≤ t < t_stop are processed. The customer id of an arrival is its position in the list (0, 1, 2, …). Arrivals at or after t_stop are not processed.
- Fixed service: if the service list is given, the k-th customer to start service at or after t_start uses the k-th value of the list as its service requirement. Customers already in service at t_start do not use the list; they use their total if the state gives one. When the list runs out, the requirement is drawn from the model in Input models.
- A customer in the given state with total given uses it. A customer with total not given has its total drawn as described in Input models.

**Outputs over the window [t_start, t_stop).**
- y1: the mean of (departure time − arrival time) over the customers who depart at times t with t_start ≤ t < t_stop. The arrival time is the customer's arrival time, which may be before t_start. y1 is NaN if no customer departs in the window.
- y2: the total length of the part of [t_start, t_stop) during which Server 2 is serving a customer, divided by (t_stop − t_start). A service in progress at t_start counts from t_start. A service in progress at t_stop counts up to t_stop.
- n_balk: the number of balk events processed in the window.

**Recorded state at t_stop.** The state after every processed event, given as the waiting customers in queue order (with their arrival times), and for each server either nothing (idle) or the customer in service with its arrival time, its elapsed service (time received from the start of service up to t_stop) and its total service requirement, filled in for every customer in service. A customer whose service ends exactly at t_stop has not departed, since the departure at t_stop is not processed. It is reported as still in service with elapsed equal to its total.

**Random numbers.** Use only the generator passed in for all random draws.

### Input models

1. **Arrivals.** Customers arrive at random. Arrivals in each period form a homogeneous Poisson process with a rate that depends only on the period p (0 to 15). The rate is in customers per minute. Fit 16 rates, one per period, pooled over all days: the number of arrivals in period p over all days in the data, divided by the total number of minutes observed in period p (the number of days × 30). Arrivals that balk are included in this count. In simulation, when arrivals are not fixed, generate the arrivals in the window by drawing successive exponential gaps with the rate of the period, starting from t_start. Customers who balk are still arrivals.

2. **Service requirements.** Lognormal, the same for both servers and the same in every period and on every day. The logarithm of the service requirement is normal with mean μ and standard deviation σ. Fit μ and σ by maximum likelihood on all service requirements in the data, pooled over periods. For a customer that starts service in simulation, draw the requirement as exp(μ + σZ), with Z a standard normal draw from the generator.

3. **Remaining service of a customer already in service at t_start.** If its total is not given, its total is drawn conditional on exceeding its elapsed service e. Let F(x) = Φ((ln x − μ)/σ) for x > 0, with F(0) = 0, where Φ is the standard normal distribution function. Draw U uniformly on [0, 1) from the generator and set u = F(e) + (1 − F(e))·U. The total is exp(μ + σΦ⁻¹(u)). The remaining service is total − e. If e = 0 the total is drawn unconditionally.

## Data (days 1–15)

- `data/history.jsonl`: one line per 30-minute period (16 periods per day, day starts empty). Fields:
  - `day`, `period` (0–15)
  - `state`: the system state at the start of the period (see the interface below)
  - `arrivals`: arrival times within the period, in minutes from the period start, including customers who balked
  - `service`: service requirements (minutes) of the customers who started service during the period, in the order they started
  - `y1`, `y2`, `n_balk`: the recorded outputs (defined below)
- `data/events.csv`: the event log, with columns `day, period, time, event, customer, server`. Events are `arrive`, `balk`, `start`, `depart`; `server` is 1 or 2 for `start` and `depart`. Customer ids are numbered within each period: arrivals of the period are 0, 1, 2, … in order of arrival; customers already in the system at the period start have negative ids (−1, −2, … for the queue, front first; −100 for the customer in Server 1 and −101 for the customer in Server 2).

## Outputs per period

- `y1`: mean time in system (minutes, arrival to departure) of the customers who **depart** during the period, or NaN if none depart
- `y2`: fraction of the period during which Server 2 is busy serving
- `n_balk`: number of arrivals that balked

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
    {'y': (y1, y2), 'n_balk': int}, plus 'events' and 'state' when record=True."""
```

- `params`: a dict returned by `fit()`. If `None`, use the parameters in `sim/params.json`, loaded once at import.
- `state`: the system state at time `t_start`, just before any event at `t_start` is processed: `{'queue': [a, ...], 'servers': [s1, s2], 'ids': ids}`
  - `queue`: arrival times of the waiting customers, in queue order (times are in minutes relative to the **period start**, so they are ≤ `t_start`)
  - `s1`, `s2`: `None` if idle, otherwise `{'arr': a, 'elapsed': e, 'total': s_or_None}`: the customer's arrival time, the service time already received by `t_start`, and the full service requirement. `total` is given only when service is fixed to history; when it is `None`, simulate the remaining service time given the elapsed time. A customer whose `total − elapsed` is 0 departs at `t_start`
  - `ids` (optional): `{'queue': [id, ...], 'servers': [id_or_None, id_or_None]}`, the customer ids of the waiting customers and of the customers in service. If it is missing, use the ids of `events.csv`: −1, −2, … for the queue, front first, −100 for Server 1's customer and −101 for Server 2's
- `period`: period of the day, 0–15
- `fixed`: `{'arrivals': list or None, 'service': list or None}`
  - `arrivals` given: the arrival times of the **whole** period, in minutes from the period start. Use exactly these times instead of simulating arrivals; arrivals before `t_start` are already in `state` and must be skipped. The customer id of an arrival is its position in this list (0, 1, 2, …), as in `events.csv`
  - `service` given: service requirements, in order, for the customers who **start** service at or after `t_start`; if they run out, simulate further ones
  - `None`: simulate that input from your fitted model. Simulated arrivals are numbered 0, 1, 2, … from `t_start`
- `rng`: a `numpy.random.Generator`. Use it for **all** randomness
- `t_start`, `t_stop`: simulate from `t_start` and process every event at a time `t` with `t_start ≤ t < t_stop`. Events exactly at `t_start` are processed (in the order of processing above); events at `t_stop` or later are not. The defaults simulate the whole period
- `y1`, `y2`, `n_balk` are computed over `[t_start, t_stop)`: `y1` from the customers who depart in that window, `y2` as the fraction of the window during which Server 2 is busy
- `record=True`: also return
  - `'events'`: a list of every event processed, in processing order, each as a tuple `(time, event, customer, server)` with `event` one of `'arrive'`, `'balk'`, `'start'`, `'depart'`, `customer` the customer id, and `server` 1 or 2 for `'start'` and `'depart'` and `None` otherwise. Times are relative to the period start, as in `events.csv`. A balking customer has a `'balk'` event and no `'arrive'` event
  - `'state'`: the state at `t_stop` (after every event before `t_stop`), in the same format as the input `state` including `'ids'`, with `elapsed` measured up to `t_stop` and `total` filled in for every customer in service

The simulator must not read files at call time beyond what it loads once at import (for example `sim/params.json`). It must not read `data/` at call time.

## How you will work

You work in rounds. When you have a version ready, end your message with a line `READY FOR REVIEW` and a short summary of what you built or changed.

After each `READY FOR REVIEW`, a separate validation team tests your simulator against the historical data (days 1–15). It checks the logic by starting your simulator in the recorded state before every recorded event and comparing what it does with what happened, and it checks the input models statistically. **The results go to the collector, not to you.** The collector decides whether the System description needs to change. When it has changed, you will be asked to build again; read this file from disk and update your model to match the new description.
