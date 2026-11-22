I've built the first version of the model in `sim/`, implementing the System description as written. I checked that it runs and follows the stated rules on states I made up. I did not validate it against the recorded outputs; that is left to the validation team.

**Files read since the start of the session:** `CLAUDE.md`, `data/history.jsonl` (to inspect it and fit parameters), and the first five lines of `data/events.csv` (to see its format only). `sim/`, `tmp/` and `feedback/` were empty, so there was no existing code to ignore and no feedback yet.

**Comparison with CLAUDE.md:** I re-read the file from disk. Because `sim/` was empty, this is a fresh build of every rule and input model; nothing older had to be updated.

### `sim/fit.py`: `fit(data_dir)`
- **Arrivals:** one Poisson rate per period, computed as all recorded arrivals (balked ones included) divided by (number of days × 30 minutes). The rates run from 0.26 to 1.14 per minute, with peaks in periods 4 and 11.
- **Service:** one lognormal fitted by maximum likelihood to all 4,471 recorded service requirements: μ = 0.3055 and σ = 0.5523 on the log scale.
- The fitted values are saved in `sim/params.json`. The script works on any folder with the same file format.

### `sim/simulator.py`: `simulate_period(...)`
- **Capacity:** at most 8 customers in the system. An arrival who finds 8 balks; the balk is counted and recorded, with no `'arrive'` event.
- **Queue and Server 1:** one first-come-first-served queue, and service is never interrupted. Server 1 takes the head of the queue when it is idle and the queue is not empty. It checks only when a customer joins the queue or when Server 1 finishes a service.
- **Server 2:** it starts a customer only if it is idle and at least 5 are waiting, counted after Server 1 has taken its customer. It checks only when Server 2 finishes a service or when a customer joins the queue.
- **Same-instant order:** departures (Server 1, then Server 2), then arrivals, then starts (Server 1, then Server 2).
- **Customer already in service with no recorded total:** the full service time is drawn from the lognormal truncated to (elapsed, ∞), using the inverse CDF, with a stable branch for the upper tail.
- **Inputs:**
  - Fixed arrival times are used as given; those before `t_start` are skipped, and each customer's id is its position in the list.
  - Fixed service times are used in order for customers who start at or after `t_start`; when they run out, more are drawn from the lognormal.
  - Simulated arrivals use the rate of the current period.
  - All randomness comes from `rng`.
- **Outputs and recording:**
  - Events are processed for times `t_start ≤ t < t_stop`.
  - `y1` and `y2` cover that window.
  - The end state includes ids, elapsed time up to `t_stop`, and the full service time for every customer in service.

### Debug checks (`tmp/debug.py`, made-up states only)
- **Burst of arrivals:** Server 2 started exactly when the 5th customer was waiting, and the 9th and 10th arrivals balked.
- **After a Server 2 departure:** Server 2 stayed idle when only 3 were waiting.
- **Server 2 busy fraction:** `y2` came out right (20 of 30 minutes = 0.667).
- **Departure at `t_start`:** a customer whose remaining service was 0 departed at `t_start`, before a simultaneous arrival.
- **Truncated draws:** they were always longer than the elapsed time.
- **End state:** it was recorded correctly.

### How well the named input families fit the recorded inputs
- **Service (lognormal):** fits well; Kolmogorov–Smirnov test p = 0.27.
- **Arrivals (exponential gaps):** fits somewhat poorly. Gaps between arrivals, scaled by each period's rate, against an exponential: KS p = 0.009. In some periods the arrival counts vary more or less than a Poisson process would give (variance/mean from 0.40 to 1.52). This may mean the rate changes within a period. As instructed, I kept the stated family.

READY FOR REVIEW
First version, built as the System description states: capacity 8 with balking, one first-come-first-served queue, Server 1 serving whenever it is idle, Server 2 starting only when 5 or more are waiting (checked when a customer joins or Server 2 finishes), and the stated order of events at the same instant. Arrivals are Poisson with one rate per period; service is lognormal (μ = 0.3055, σ = 0.5523), with a truncated draw for customers already in service.