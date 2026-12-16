I re-read `CLAUDE.md` from disk and compared it with the model, rule by rule and input model by input model. **Nothing has changed**, so I left the model as it is. Refitting the data gives exactly the parameters already saved in `sim/params.json`, and the made-up debug scenarios still run as before.

**Files read since my last message:** `CLAUDE.md` (all of it, lines 1–143), `sim/params.json` (loaded by the refit check). Nothing outside the builder folder.

What I compared, with where each rule is in `sim/simulator.py`:

| Rule in the description | Quoted line | Where the model does it |
|---|---|---|
| Capacity | "The capacity is **8**." | `CAPACITY = 8` |
| Balking | "If that count is 8, the customer balks … Record a `balk` event and no `arrive` event." | `arrive()`: if 8 or more in the system, count it and record `balk` only |
| Queue | "One first-come-first-served queue. Whichever server starts a customer always takes the customer at the front" | `start()` takes the front of the queue |
| Server 1 | "Server 1 starts the front customer whenever Server 1 is idle and the queue is not empty." | checked after an admission and after a Server 1 departure |
| Server 2 | "only if Server 2 is idle and **at least 5 customers are waiting** … checked at exactly two kinds of moments: 1. right after a customer is admitted … 2. right after Server 2 finishes a service" | `S2_THRESHOLD = 5`; checked only in `arrive()` (after Server 1's rule) and in Server 2's departure; takes one customer per check |
| Service | "non-preemptive … drawn when the customer starts service (in the order customers start service) and does not depend on which server" | `next_service()` is called when a customer starts: fixed list first, then a lognormal draw |
| Same-instant order | "Departures at a given time are processed before arrivals … process Server 1's departure (and its start rule) first, then Server 2's." | main loop: departure if its time ≤ the next arrival; Server 1 wins a tie |
| Zero remaining service | "remaining service time is 0 at `t_start` departs at `t_start`, before any arrival" | departure time = `t_start` + 0, and departures win ties |
| Outputs | `y1` mean time in system of departures in the window (NaN if none); `y2` Server 2 busy share including carried-over service; `n_balk` | unchanged |
| Arrivals | "16 rates, one per period … mean number of arrivals (balked customers included) … divided by 30 minutes … exponential inter-arrival times" | `fit.py` rates; exponential gaps between arrivals in `simulate_period` |
| Service times | "**lognormal** … Fit by maximum likelihood to all recorded service requirements … pooled"; "conditional on `S > e` (for example by inverse-CDF sampling …)" | `fit.py`: log-mean 0.3055, log-sd 0.5523; `_draw_conditional_service` uses the inverse CDF |
| Interface | `simulate_period(state, period, fixed, rng, params=None, t_start=0.0, t_stop=30.0, record=False)`, default ids −1, −2, … / −100 / −101, event tuples, end state with `ids`, `elapsed` and `total` | unchanged |

READY FOR REVIEW
No changes. The System description in `CLAUDE.md` is the same as the one the current model was built from, so `sim/fit.py`, `sim/params.json` and `sim/simulator.py` stay as they were.