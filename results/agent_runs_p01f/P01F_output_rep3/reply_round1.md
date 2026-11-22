I built the model in `sim/`. It follows the System description exactly as written; I changed no rules because there is no feedback yet. Before building I re-read `CLAUDE.md` from disk. `sim/` was empty, so there was no earlier model to compare against.

**Files read since my last message:** `CLAUDE.md`, `data/history.jsonl` (start of the file, plus a script that read all of it to check the state format), `data/events.csv` (first 5 lines). I also checked the folder listings: `sim/`, `tmp/` and `feedback/` were all empty.

### `sim/fit.py`
`fit(data_dir)` reads `history.jsonl` from whatever folder it's given.
- **Arrivals:** one Poisson rate per period, calculated as all arrivals in that period (balked ones included) divided by (number of days × 30). The rates range from 0.264 per minute in period 0 to 1.142 per minute in period 11.
- **Service:** one lognormal fitted by maximum likelihood to all 4,471 recorded service times, giving μ = 0.3055 and σ = 0.5523.
- The fitted values are saved in `sim/params.json`.

**Fit to the recorded inputs** (script: `tmp/check_inputs.py`):
- **Service:** the lognormal fits well. The KS test gives p = 0.27, and the model's mean (1.581) is close to the data's (1.577).
- **Arrivals:** the gaps between arrivals, scaled by each period's rate, give a KS p-value of 0.009 against an exponential. That check is only rough because it ignores that gaps are cut off at the period edges. The per-period counts have variance/mean ratios between 0.4 and 1.5, which is roughly what a Poisson process gives. I kept the family as instructed.

### `sim/simulator.py`
`simulate_period` is an event-by-event simulator that implements the stated rules:
- **Capacity:** at most 8 customers in the system. An arrival who finds 8 balks and gets a `balk` event with no `arrive` event.
- **Queue:** one first-come-first-served queue, and service is never interrupted.
- **Server 1:** starts the head of the queue whenever it is idle and the queue is not empty.
- **Server 2:** starts the head of the queue only if it is idle and at least 5 are waiting, counted after Server 1 has taken its customer. It checks only when it finishes a service or when a customer joins the queue at that instant.
- **Order at the same instant:** departures, then arrivals (balk check, then joining), then starts (Server 1 first, then Server 2).
- **Customer already in service with an unknown total:** the full requirement is drawn from the lognormal conditioned on being longer than the time already served.
- **Interface:**
  - Fixed inputs work as specified: given arrivals before `t_start` are skipped, and given service times run out into simulated ones.
  - Customer ids follow the given rules.
  - `y1`, `y2` and `n_balk` are computed over [`t_start`, `t_stop`).
  - With `record=True`, it also returns the events and the end state, including `ids`, the elapsed time up to `t_stop`, and `total` for every customer in service.

**Debug runs** (script: `tmp/debug_sim.py`): I ran it only on states I made up. It handled each of these correctly:
- The 5-waiting threshold for Server 2.
- Balking at 8.
- A customer with 0 remaining service departing at `t_start`.
- The same-instant order: a departure, then an arrival that brings the queue to 5, then Server 1 and Server 2 both starting.
- Server 2 staying idle when the start state already has 5 waiting and no event triggers its check.
- Partial windows.
- The end-state bookkeeping.

I did not compare the outputs with the history.

READY FOR REVIEW
First version, built exactly to the System description: Poisson arrivals with one rate per period, one lognormal for all service times, capacity 8, Server 1 always takes the head of the queue, Server 2 starts only when at least 5 are waiting and only when it finishes a service or a customer joins the queue, and departures → arrivals → starts at the same instant.