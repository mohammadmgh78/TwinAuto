I built the model in `sim/` and it is ready for its first review. It follows the System description exactly as written; no rules are changed, because there is no feedback yet. I tested it only on states I made up, and I did no validation against the recorded outputs.

**Files read since my last message:** `CLAUDE.md` (re-read from disk, as required), the first lines of `data/history.jsonl` and `data/events.csv`, and all of `data/history.jsonl` and `sim/params.json` through my scripts in `tmp/`. `sim/` and `tmp/` were empty, so there was no earlier model to compare against.

**`sim/fit.py`**
- `fit(data_dir)` works on any folder in the same format as `data/`. Running it as a script writes `sim/params.json`.
- **Arrivals:** one Poisson rate per period, counting all arrivals (including balks) and dividing by days × 30 minutes. The rates run from 0.26/min in period 0 to 1.14/min in period 11.
- **Service:** one lognormal fitted by maximum likelihood to all 4,471 recorded service times: μ = 0.3055 and σ = 0.5523 (on the log scale).

**`sim/simulator.py`**: `simulate_period` has the required interface.
- **Capacity:** at most 8 in the system; an arrival that finds 8 balks.
- **Queue:** one first-come-first-served queue.
- **Server 1:** starts the head of the queue whenever it is idle and someone is waiting.
- **Server 2:** starts only if it is idle and at least 5 are waiting, counted after Server 1 has taken its customer. It checks only at moments when Server 2 finished a service or a customer joined the queue.
- **Same-instant order:** departures (Server 1, then Server 2), then arrivals (balk check, then join), then starts (Server 1, then Server 2).
- **Customers already in service with unknown total:** their full service time is drawn from the lognormal conditioned on being longer than the time already served. A customer with zero time remaining departs at `t_start`.
- **Fixed inputs:** fixed arrivals before `t_start` are skipped and keep their position in the list as their id. Fixed service times are used in order and simulated ones are drawn once they run out.
- **Outputs:** `y1`, `y2` and `n_balk` cover only `[t_start, t_stop)`. With `record=True` it also returns the events and the end state (ids, `elapsed` up to `t_stop`, `total` filled in).

**Debug runs on made-up states:**
- With 4 waiting, an arrival made 5 and Server 2 started the head of the queue.
- Arrivals that found 8 in the system balked.
- A customer with zero time remaining departed at `t_start`, then an arrival joined, then Server 1 started.
- The end-state ids, `elapsed` and `total` came out correct.

**Input-model check against recorded inputs only:**
- **Service:** the lognormal fits well (Kolmogorov–Smirnov p = 0.27, quantiles close). The fitted 99th percentile (4.9 min) is a little heavier than the data (4.5 min).
- **Arrivals:** within each period the gaps between arrivals look exponential (all p ≥ 0.08). The variance of daily counts is roughly equal to the mean, as a Poisson process would give, though a few periods are under- or over-dispersed (periods 6 and 15 low, period 3 high). With only 15 days this is not conclusive; I am noting it, not changing the model.

READY FOR REVIEW
First version, built exactly to the System description: `sim/fit.py` (Poisson rate per period, one lognormal for service fitted by maximum likelihood, saved in `sim/params.json`) and `sim/simulator.py` (8-customer capacity with balking, one FCFS queue, Server 1 always works, Server 2 works only when at least 5 are waiting and checks only at its own service completions and when a customer joins, stated same-instant order, conditioned lognormal for service already under way, full event and end-state recording).