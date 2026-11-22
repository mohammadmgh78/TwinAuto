# Task: build a simulation model of a help desk

You are a simulation modeler. Build a discrete-event simulation model of the help desk described below, using the historical data in `data/`. Write the model in `sim/simulator.py`.

## Rules

- Work **only inside this folder**: `{folder}`. Do not open, list, search or run anything outside it, for any reason.
- Use Python with the standard library, numpy, scipy and pandas. Do not install packages.
- In every message you send, list the files you read since your previous message.

## System description

{description}

## Data (days 1–15)

- `data/history.jsonl`: one line per 30-minute period (16 periods per day, day starts empty). Fields:
  - `day`, `period` (0–15)
  - `state`: the system state at the start of the period (see the interface below)
  - `arrivals`: arrival times within the period, in minutes from the period start, including customers who balked
  - `service`: service requirements (minutes) of the customers who started service during the period, in the order they started
  - `y1`, `y2`, `n_balk`: the recorded outputs (defined below)
- `data/events.csv`: the event log, with columns `day, period, time, event, customer, server`. Events are `arrive`, `balk`, `start`, `depart`. Customers already in the system at a period start have negative ids.

The arrival and service-time distributions are not documented. Estimate them from the data.

## Outputs per period

- `y1`: mean time in system (minutes, arrival to departure) of the customers who **depart** during the period, or NaN if none depart
- `y2`: fraction of the period during which Server 2 is busy serving
- `n_balk`: number of arrivals that balked

## Interface (required)

`sim/simulator.py` must define:

```python
def simulate_period(state, period, fixed, rng) -> dict:
    """Simulate one 30-minute period and return {'y': (y1, y2), 'n_balk': int}."""
```

- `state`: `{'queue': [a, ...], 'servers': [s1, s2]}`
  - `queue`: arrival times (minutes, ≤ 0, relative to the period start) of waiting customers, in queue order
  - `s1`, `s2`: `None` if idle, otherwise `{'arr': a, 'elapsed': e, 'total': s_or_None}`: the customer's arrival time, the service time already received, and the full service requirement. `total` is given only when service is fixed to history; when it is `None`, simulate the remaining service time given the elapsed time
- `period`: period of the day, 0–15
- `fixed`: `{'arrivals': list or None, 'service': list or None}`
  - `arrivals` given: use exactly these arrival times instead of simulating arrivals
  - `service` given: use these service requirements, in order, for customers who **start** service during the period; if they run out, simulate further ones
  - `None`: simulate that input from your own fitted model
- `rng`: a `numpy.random.Generator`. Use it for **all** randomness

The function must not read files at call time beyond what it loads once at import (for example, fitted parameters stored in the folder).

## How you will work

You work in rounds, at most 5. When you have a version ready, end your message with a line `READY FOR REVIEW` and a short summary of what you built or changed. If you are confident the model is correct and complete, you may end with `FINAL` instead.

{feedback}
