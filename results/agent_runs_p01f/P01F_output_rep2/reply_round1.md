I've built the simulator and the fitting code in `sim/`, following the System description exactly as written. It runs on made-up test cases; I have not validated it against the recorded outputs, since that is the validation team's job.

**Files read since the start:** `CLAUDE.md`, plus the first lines of `data/history.jsonl` and `data/events.csv` to check their format. `sim/`, `tmp/` and `feedback/` were empty.

**`sim/fit.py`** has `fit(data_dir)`, which works on any folder in the same format. It writes `sim/params.json`.
- **Arrivals:** one rate per period: all recorded arrivals in that period (balked ones included) divided by (number of days × 30). The rates run from 0.264/min in period 0 to 1.142/min in period 11, with peaks in periods 4 and 11.
- **Service:** one lognormal fitted by maximum likelihood to all 4471 recorded service requirements: mean of log service time 0.3055, standard deviation 0.5523.

**`sim/simulator.py`** has `simulate_period(...)` with the required interface. It implements these rules:
- **Capacity:** at most 8 in the system. An arrival that finds 8 balks; it gets a `'balk'` event and no `'arrive'` event.
- **Queue:** one first-come-first-served queue, and service runs to completion once started.
- **Server 1** starts the head of the queue whenever it is idle and the queue is not empty.
- **Server 2** starts a customer only if it is idle and at least 5 are waiting, counted after Server 1 has taken its customer. It checks only when a customer joins the queue or when Server 2 itself finishes a service.
- **Same instant:** departures first, then arrivals (balk check, then join), then starts (Server 1, then Server 2).
- **Starting state:** at `t_start`, the start check runs once for both servers. This handles a state recorded just before a start that is due at that moment. Under the stated rules an idle server with a qualifying queue can't last, so this doesn't change the logic.
- **Customers already in service** with `total=None` get their full service drawn from the lognormal conditioned on S > elapsed. Otherwise the remaining time is `total − elapsed`.
- **Inputs:** given arrival times at or after `t_start` are used exactly, numbered by their position in the list. Given service times are used in the order customers start, and further ones are drawn once they run out.
- **Outputs:** `y1`, `y2` and `n_balk` are computed over `[t_start, t_stop)`. With `record=True` it also returns the events and the end state, including ids and the filled-in `total`.

**Debug runs (made-up inputs, `tmp/debug.py`):**
- With a burst of arrivals, Server 2 started exactly when the 5th customer was waiting.
- The 9th and 10th arrivals balked.
- After its first service, Server 2 restarted because 5 were still waiting; after the next one it went idle with 3 waiting.
- Partial windows, conditioned remaining service and the end state all came out correctly.

**How well the input models match the recorded inputs (`tmp/inputcheck.py`):**
- **Service:** the lognormal fits well (KS p = 0.27, quantiles match). It slightly overstates the extreme upper tail: the fitted 99th percentile is 4.90 versus 4.55 in the data.
- **Arrivals:** exponential gaps scaled by each period's rate fit only moderately (KS p ≈ 0.009). The day-to-day spread of counts is wider than Poisson in some periods (e.g. period 3: mean 25.6, variance 37.4) and narrower in others (period 6: 13.4 vs 5.4). This may mean the rate varies within periods or between days. I kept the stated family, as the rules require.

READY FOR REVIEW
First version: the System description implemented as written. Poisson arrivals with one rate per period; one lognormal service time shared by both servers; capacity 8 with balking; Server 1 serves whenever possible; Server 2 is an overflow server that starts only when at least 5 are waiting, checked on a join or its own completion.