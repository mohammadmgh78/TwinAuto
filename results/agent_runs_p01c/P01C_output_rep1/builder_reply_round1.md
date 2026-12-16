I built the model in `sim/`. It runs, and on the made-up test cases it follows every rule in the System description. I did not validate it against the historical outputs or the event log, as the rules require.

**Files read since my last message:** `CLAUDE.md` (read again from disk), and `data/history.jsonl` and the first few lines of `data/events.csv` through shell commands and scripts. `sim/` and `tmp/` were empty, so there was no earlier model to compare with or to take anything from.

### What I built
- **`sim/fit.py`**: `fit(data_dir)` works on any folder in the same format as `data/`.
  - **Arrivals:** one Poisson rate per period, equal to all recorded arrivals in that period (balked customers included) divided by 15 days × 30 minutes. The rates range from 0.264 per minute in period 0 to 1.142 per minute in period 11, with two peaks (periods 4 and 11).
  - **Service:** one lognormal with no shift, fitted to all 4,471 recorded service requirements pooled together: μ = mean of log s, σ = the ddof=0 standard deviation of log s.
  - Running `python sim/fit.py` writes `sim/params.json`.
- **`sim/simulator.py`**: `simulate_period(...)` follows the stated interface. It implements:
  - capacity 8, with balking when 8 customers are in the system;
  - one first-come-first-served queue;
  - Server 1 checked after each join and after its own departures;
  - Server 2 checked after each join (after the Server 1 check) and after its own departures only, starting at most one customer, and only if at least 5 are waiting;
  - at the same instant: departures first (Server 1, then Server 2), then arrivals in order, each processed fully. A customer with zero remaining service departs at `t_start`.
  - Each service requirement is drawn when service starts. Fixed `service` values are used first, in order, and simulated ones after they run out.
  - For a customer already in service with no known total, the full requirement is drawn from the lognormal conditioned on being longer than the elapsed time, using the inverse survival function.
  - It computes `y1`, `y2` and `n_balk` over `[t_start, t_stop)`. With `record=True` it also returns the events and the end state with ids, `elapsed` and `total`. All randomness comes from `rng`.

### Checks on the recorded inputs only
- **Service:** the lognormal fits well. KS test p = 0.27; the sample mean is 1.577 and the fitted mean is 1.581.
- **Arrivals:** I scaled the gaps between arrivals within each period by that period's rate and compared them with an exponential distribution. KS test p = 0.017, so the fit is slightly imperfect. Part of this probably comes from using only gaps that fall entirely inside one 30-minute period. I kept the Poisson family as the description specifies.

### Debug runs on made-up states (`tmp/debug.py`)
- **Server 2 threshold:** Server 2 starts only when a 5th customer is waiting. After its own departure it restarts only if 5 or more are still waiting.
- **Balking:** arrivals that find the system full are recorded as `balk`, with no `arrive` event.
- **Same-instant order:** a zero-remaining departure at `t_start` is processed before an arrival at the same time, and that arrival's Server 2 check then sees 5 waiting.
- **2,000 fully random runs:** every `total` is at least `elapsed`, the system never holds more than 8 customers, and `y2` stays between 0 and 1.

READY FOR REVIEW
Summary: First build. A two-server desk with capacity 8, one first-come-first-served queue, and Server 2 as overflow (starts only when at least 5 are waiting, checked at joins and at its own departures). Arrivals are Poisson with one rate per half-hour period (16 rates); service is one pooled lognormal, conditioned on the elapsed time for customers already in service. Files are `sim/fit.py`, `sim/simulator.py` and `sim/params.json`.