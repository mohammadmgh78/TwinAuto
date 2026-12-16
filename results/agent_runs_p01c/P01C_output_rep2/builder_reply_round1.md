I read `CLAUDE.md` from disk again before building. `sim/` was empty, so this is a new build, not an update, and there was no earlier model to compare against.

**Files read since my last message:** `CLAUDE.md`, `data/history.jsonl` (first lines, then all of it through scripts), `data/events.csv` (header and first 4 lines only, to see the format), `sim/params.json` (output I generated). Nothing outside the builder folder.

## What I built

**`sim/fit.py`**, `fit(data_dir)`: this works on any folder in the same format as `data/`. Running `python sim/fit.py` writes `sim/params.json`.
- **Arrivals:** one rate per period, equal to the mean number of arrivals in that period over the 15 days (balked customers included) divided by 30. The rates run from 0.264/min in period 0 to 1.142/min in period 11, with peaks in periods 4 and 11.
- **Service:** a lognormal fitted by maximum likelihood to all 4,471 recorded service times pooled. The fitted log-mean is 0.3055 and the log-standard-deviation is 0.5523.

**`sim/simulator.py`**, `simulate_period(...)` as the interface specifies. It follows the description exactly:
- **Capacity:** the limit is 8 in the system. A customer who arrives when 8 are already there balks: a `balk` event is recorded and no `arrive` event.
- **Queue:** there is one first-come-first-served queue, and whichever server starts a customer takes the one at the front.
- **Server 1:** it starts the front customer when it is idle and someone is waiting. This is checked when a customer is admitted and when Server 1 finishes a service.
- **Server 2 (overflow):** it is checked only right after an admission (after Server 1's rule) and right after its own service ends. It takes one customer, and only if at least 5 are waiting.
- **Same-instant order:** departures come before arrivals, and Server 1's departure comes before Server 2's. A customer whose remaining service is 0 at `t_start` departs at `t_start`.
- **Service times:** they are drawn when a customer starts, in start order. Fixed service times are used first; when the list runs out, further times are drawn. If a customer is already in service with an unknown total, the total is drawn from the lognormal conditional on being longer than the time already served, using the inverse CDF.
- **Outputs:** `y1` is the mean time in system of customers who depart in the window, `y2` is the share of the window Server 2 is busy (a carried-over service counts), and `n_balk` is the number of balks. With `record=True` it also returns the events and the end state, with ids, elapsed time up to `t_stop`, and the total service time filled in.
- **Randomness and files:** all randomness comes from the `rng` you pass in. `params.json` is loaded once at import, and nothing is read at call time.

## Checks on the recorded inputs only
- **Service:** the lognormal fit is good (KS D = 0.015, p = 0.27).
- **Arrivals:** within each period, arrival times look uniform (KS p = 0.09). Count variance is close to the mean in most periods, as a Poisson process should give, with a few exceptions: in period 4 the variance is 23.9 against a mean of 32.7, in period 3 it is 37.4 against 25.6, and in period 15 it is 3.6 against 8.1. With only 15 days per period I don't take this as clear evidence against the Poisson model.

## Debug runs (made-up states only, in `tmp/debug.py`)
- **Overflow:** Server 2 started exactly when the 5th customer was waiting, and again after its own departure when 5 or more were waiting.
- **Balking:** customers balked once 8 were in the system, and `n_balk` counted them.
- **Same-instant ties:** with two departures and an arrival all at `t_start`, the order was Server 1's departure, its start, Server 2's departure, its start, then the arrival.
- **Conditional draw:** an unknown total with a large elapsed time worked.
- **Split window:** running [0, 30) gave exactly the same events, end state and `y2` as running [0, 15) and then [15, 30) from the recorded state.

I did not validate any outputs against the history.

READY FOR REVIEW
This is a first build of `sim/fit.py`, `sim/params.json` and `sim/simulator.py`. It has 16 arrival rates, one per period, a pooled lognormal for service times (log-mean 0.3055, log-sd 0.5523), capacity 8 with balking, one first-come-first-served queue, Server 1 working whenever possible, and Server 2 as an overflow server that starts only when at least 5 are waiting and is checked only after an admission or its own departure. It follows the event ordering and recording interface as specified.