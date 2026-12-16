I've built the model. `sim/` was empty, so everything there is new. I ran it on made-up states to debug it, but I haven't checked it against the history, which is left to the validation team.

**Files read since your message:** `CLAUDE.md` (from disk), the first part of `data/history.jsonl` and the first rows of `data/events.csv`. After that I read `data/history.jsonl` in full through scripts, `data/events.csv` only for its column layout, and `sim/params.json`.

## What I built
- **`sim/fit.py`**: `fit(data_dir)` estimates the two input models from any folder in this format. Running `python sim/fit.py` writes `sim/params.json`.
  - **Arrivals:** one rate per period, equal to all recorded arrivals in that period (balked customers included) divided by days × 30. The 15 days give rates from 0.264/min (period 0) up to 1.142/min (period 11).
  - **Service:** lognormal fitted by maximum likelihood on all 4,471 recorded service requirements: μ = 0.3055, σ = 0.5523 (mean log and its standard deviation).
- **`sim/simulator.py`**: `simulate_period(...)`, following the System description exactly:
  - Capacity is 8. An arrival that finds 8 in the system balks and gets only a `balk` event.
  - One first-come-first-served line.
  - Server 1 starts the front customer whenever it is idle and the line is not empty.
  - Server 2 starts a customer only if it is idle and at least 5 are waiting, counted after Server 1's rule. It is checked when Server 2 becomes free and when a customer joins the line.
  - Service is never interrupted.
  - Events at the same instant run departures first (Server 1 before Server 2), then arrivals in time order. The start rules are checked after each event.
  - Outputs (`y1`, `y2`, `n_balk`) are computed over [t_start, t_stop).
  - When `record=True` it returns the event list and the end state (with ids, `elapsed` up to t_stop and `total` filled in).
  - Fixed arrival and service lists are used as given; arrivals before t_start are skipped, and extra service times are drawn once the list runs out.
  - A customer in service with no `total` gets a remaining time drawn from the lognormal conditioned on S > elapsed, using the inverse CDF on the upper tail. All randomness comes from `rng`, and `params.json` is loaded once at import.

## One interface choice
The state passed in is the state just before any event at t_start. Before processing any events, the simulator applies the start rules once at t_start (Server 1, then Server 2). This means that if the state was taken between a departure and the start it triggers, that start is still carried out. For any state the rules themselves can produce, this changes nothing.

## How well the named families fit the recorded inputs
- **Service, lognormal:** fits well. KS gives p ≈ 0.27, though this is approximate because the parameters were estimated from the same data. Model mean is 1.581 against 1.577 in the data, and the logs are close to symmetric.
- **Arrivals, Poisson per period:** fits well. The day-to-day counts show no excess variation (dispersion test p ≈ 0.41), and arrival times within a period are spread close to evenly (KS p ≈ 0.09).

## Debugging on made-up inputs
- **Burst of arrivals:** Server 2 started at exactly 5 waiting, the 9th arrival in the system balked, and `y2` matched a hand calculation.
- **Partial window:** a departure exactly at t_start was handled correctly, and the conditional draw for a customer already in service worked.
- **Pending start:** a state with Server 1 idle and a customer waiting started that customer at t_start.
- **Speed:** about 0.05 ms per simulated period.

Scratch scripts are in `tmp/` (`debug.py`, `inputcheck.py`).

READY FOR REVIEW
Built a model of the help desk from the current System description: the logic is implemented as written, arrivals use per-period Poisson rates and service times use a lognormal (μ=0.3055, σ=0.5523), both fitted by maximum likelihood. The simulator records its events and end state.