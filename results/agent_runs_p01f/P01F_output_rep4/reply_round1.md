I've built the first version of the model in `sim/`, following the System description exactly as written; no rules were changed. The `sim/` and `feedback/` folders were empty when I started, so there was no earlier model to compare against.

**Files read since your message:** `CLAUDE.md` (re-read from disk), `data/history.jsonl` (first lines, then all of it through my scripts), `data/events.csv` (header and first rows), `sim/params.json` (read by my scripts).

**What I built**
- **`sim/fit.py`**: `fit(data_dir)` works on any folder in the `data/` format.
  - **Arrivals:** one rate per period, counted as all arrivals in that period (balks included) divided by days × 30 minutes. The rates run from 0.26/min in periods 0 and 15 to about 1.1/min in periods 4 and 11.
  - **Service:** one lognormal fitted by maximum likelihood to all 4471 recorded service times. The log service time has mean 0.305 and standard deviation 0.552.
  - Running the file saves these parameters to `sim/params.json`.
- **`sim/simulator.py`**: `simulate_period(...)` matches the required interface.
  - **Capacity:** at most 8 in the system; an arrival that finds 8 balks.
  - **Queue:** a single first-come-first-served queue.
  - **Server 1:** starts the head of the queue whenever it is idle and the queue isn't empty.
  - **Server 2:** starts only when it is idle and at least 5 are waiting, counted after Server 1 has taken its customer. It checks only when it finishes a service or a customer joins the queue.
  - **Same instant:** departures first, then arrivals (balk check, then join), then starts (Server 1, then Server 2).
  - **Customer already in service with no recorded total:** the full requirement is drawn from the lognormal conditioned on being longer than the time already served.
  - **Fixed inputs:** fixed service times are used in the order customers start, and simulated ones take over when the list runs out. Fixed arrivals before `t_start` are skipped, and each arrival's id is its position in the list.
  - **Outputs:** `y1`, `y2` and `n_balk` are computed over `[t_start, t_stop)`. With `record=True` it also returns the events and the end state, including ids and filled-in totals.
  - All randomness comes from `rng`, and the only file it reads is `params.json`, once at import.

**Debugging on made-up states (`tmp/debug.py`):** traced by hand, every check came out right:
- Server 2 started as soon as the queue reached 5.
- The arrival that found 8 in the system balked.
- Server 2 stayed idle when only 4 were waiting after it finished.
- A customer with zero remaining service departed at `t_start`.
- Continuing from a recorded end state worked.
- All 16 periods ran from an empty start.

**Input models against the recorded inputs (`tmp/inputcheck.py`):** both stated families look adequate.
- **Service:** a KS test against the fitted lognormal gives p = 0.27.
- **Arrivals:** arrival times within a period look uniform (KS p = 0.09). Counts per period have variance roughly equal to the mean, as a Poisson process should; period 3 is somewhat over that and periods 6 and 15 under.

I did not validate the outputs against the history.

READY FOR REVIEW
Summary: First version, implemented as the System description states. A lognormal service fitted by maximum likelihood and 16 Poisson arrival rates, one per period, are saved in `sim/params.json`. The simulator applies capacity 8 with balking, one first-come-first-served queue, Server 1 always working and Server 2 starting only with 5 or more waiting, and the stated order at the same instant. It also records events and the end state.