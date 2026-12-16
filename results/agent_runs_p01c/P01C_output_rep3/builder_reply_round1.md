I built the model in `sim/` from scratch. `sim/` was empty, so there was no earlier version to compare against, and every rule comes from the System description I re-read from disk.

**Files read since your last message:** `CLAUDE.md`, the first lines of `data/history.jsonl` and `data/events.csv` (to see the format), and `sim/params.json` (in a check script). I also loaded the full history in the fitting and input-check scripts.

## What I built

**`sim/fit.py` — `fit(data_dir)`**, which works on any folder in this format. Running it writes `sim/params.json`.
- **Arrival rates:** for each period, λ_p is the number of recorded arrivals in that period over all days (balks included) divided by days × 30 minutes. The rates go from 0.264/min (period 0) to 1.142/min (period 11).
- **Service times:** lognormal fitted by maximum likelihood on all 4,471 recorded service requirements: μ = 0.3055, σ = 0.5523.

**`sim/simulator.py` — `simulate_period(...)`** follows the description:
- **Capacity:** at most 8 in the system. An arrival that finds 8 or more balks: it gets a `balk` event, no `arrive` event, and counts in `n_balk`.
- **Queue:** one first-come-first-served queue.
- **Dispatch, after every admitted arrival and every departure:** Server 1 starts the front customer if it is idle and anyone is waiting. Then Server 2 starts the front customer if it is idle and at least 5 are waiting.
- **Same-instant order:** departures first (Server 1 before Server 2), then arrivals in order, each followed by the dispatch rule. A customer with 0 remaining service at `t_start` departs at `t_start`.
- **Service times** are assigned when service starts: from the fixed list first, then from the lognormal once the list runs out.
- **Customers already in service with no recorded total:** the remaining service is drawn from the lognormal conditional on the total exceeding the elapsed time. I compute F⁻¹(U) from the upper-tail side, which gives the same distribution but stays accurate when F(e) is close to 1.
- **Arrivals:** fixed arrivals are taken from `t_start` on, with ids equal to their position in the list. Simulated arrivals are a Poisson count on [t_start, t_stop) at the period's rate, placed uniformly, numbered from 0.
- **Outputs:** `y1`, `y2` and `n_balk` are computed over the window. With `record=True` it also returns the events and the end state, including ids and the full service time of every customer in service.
- Parameters are loaded from `params.json` once at import, and all randomness uses the `rng` passed in.

**A note on the returned state:** its times are relative to the current period's start, as the interface asks. To use it as the next period's starting state, the caller has to subtract 30 from the arrival times.

## Debug runs on made-up states (`tmp/debug.py`, `tmp/debug2.py`)
- Server 2 started exactly when the 5th customer was waiting.
- Arrivals into a full system balked, with no `arrive` event.
- A customer with 0 remaining service departed at `t_start`, before anything else.
- A full simulated day ran, passing the state from period to period with the 30-minute shift.
- Simulating [0, 12) and then [12, 30) gave exactly the same events and balk count as one run of the whole period.

## Input models checked against the recorded inputs only
- **Lognormal service:** fits well (KS test on log service times, p = 0.27).
- **Poisson arrivals:** the variance-to-mean ratio of arrival counts per period ranges from 0.4 to 1.5. With only 15 days per period that spread is roughly what a Poisson process gives.
- **Time between arrivals:** after scaling by each period's rate, a KS test against the exponential gives p ≈ 0.009, a small but significant mismatch. The test is only approximate, because the first gap in each period is measured from the period start. I kept the family the description names.

I did not compare any outputs with the history or the event log; that is left to the validation team.

READY FOR REVIEW
Summary: first build of the help desk model. Fitted 16 per-period arrival rates and a lognormal service time (μ = 0.3055, σ = 0.5523). The simulator implements capacity 8 with balking, one first-come-first-served queue, Server 1 always serving and Server 2 starting only when at least 5 are waiting, the same-instant processing order, conditional remaining service for customers already in service, and windowed `y1`/`y2`/`n_balk` with recorded events and end state.