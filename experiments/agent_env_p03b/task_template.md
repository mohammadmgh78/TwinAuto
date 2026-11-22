# Task: build a simulation model of a call center

You are a simulation modeler. The call center's operations manager has described the system below. Build a discrete-event simulation model of it, using the historical data in `data/`. Write the model in `sim/`.

## Rules

- Work **only inside this folder**: `{folder}`. Do not open, list, search or run anything outside it, for any reason.
- Put all temporary or scratch files (analysis scripts, intermediate results) in `tmp/` inside this folder. Never use any other temporary or scratch folder, including system or session temp folders.
- Use Python with the standard library, numpy, scipy and pandas. Do not install packages.
- In every message you send, list the files you read since your previous message.
{fidelity}
## System description (from the operations manager)

{description}

## Data (days 1–15)

- `data/history.jsonl`: one line per 30-minute period (16 periods per day, day starts empty). Fields:
  - `day`, `period` (0–15)
  - `state`: the system state at the start of the period (see the interface below)
  - `arrivals_premium`, `arrivals_standard`: arrival times within the period, in minutes from the period start
  - `service`: service durations (minutes) of the customers who started service during the period, in the order they started (both classes together)
  - `y1`, `y2`: the recorded outputs (defined below)
{extra_data}- `data/events.csv`: the event log, with columns `day, period, time, event, customer, server, class`. Events are `arrive`, `start`, `depart`. Customers already in the system at a period start have negative ids.

## Outputs per period

- `y1`: mean waiting time (minutes, from arrival to start of service) of the **Premium** customers who start service during the period, or NaN if none
- `y2`: the same for **Standard** customers

## Interface (required)

**`sim/fit.py`** must define:

```python
def fit(data_dir) -> dict:
    """Estimate the input models from the files in data_dir (same format as data/). Return a JSON-serializable dict of parameters."""
```

It must work on any folder with this format, not only `data/`. Save the parameters for your own data in `sim/params.json`.

**`sim/simulator.py`** must define:

```python
def simulate_period(state, period, fixed, rng, params=None) -> dict:
    """Simulate one 30-minute period and return {'y': (y1, y2)}."""
```

- `params`: a dict returned by `fit()`. If `None`, use the parameters in `sim/params.json`, loaded once at import.
- `state`: `{'queue': [c, ...], 'servers': [s1, s2, s3]}`
  - `queue`: waiting customers in arrival order, each `{'arr': a, 'cls': 'P' or 'S'}`, where `a` ≤ 0 is the arrival time relative to the period start
  - `s1`, `s2`, `s3`: `None` if idle, otherwise `{'arr': a, 'cls': 'P' or 'S', 'elapsed': e, 'total': s_or_None}`: the customer's arrival time, class, service time already received, and full service duration. `total` is given only when service is fixed to history; when it is `None`, simulate the remaining service time given the elapsed time
- `period`: period of the day, 0–15
- `fixed`: `{'arrivals_premium': list or None, 'arrivals_standard': list or None, 'service': list or None}`
  - an arrivals list given: use exactly those arrival times for that class instead of simulating them
  - `service` given: use these durations, in order, for customers who **start** service during the period; if they run out, simulate further ones
  - `None`: simulate that input from your fitted model
- `rng`: a `numpy.random.Generator`. Use it for **all** randomness

## How you will work

You work in rounds, at most 8. When you have a version ready, end your message with a line `READY FOR REVIEW` and a short summary of what you built or changed. If you are confident the model is correct and complete, you may end with `FINAL` instead.

{feedback}
