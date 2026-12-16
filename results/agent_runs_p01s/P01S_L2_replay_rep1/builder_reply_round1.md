The model is built in `sim/`. I read `CLAUDE.md` from disk first. `sim/` was empty, so this is a first build, not a rebuild, and I implemented the System description as read.

**Files read in this message:** `builder/CLAUDE.md` (from disk), `builder/data/history.jsonl` (first 1500 bytes, then in full by `sim/fit.py` for parameter estimation and the input check). I did not read `data/events.csv`.

**What I built**

- `sim/fit.py`: `fit(data_dir)` reads `history.jsonl` from any folder in that format.
  - Arrivals: one MLE rate per period, arrivals divided by 30 × days recorded for that period.
  - Service: μ and σ (divisor n) of log service requirements, pooled over all periods.
  - Running it as a script writes `sim/params.json`.
- `sim/params.json`: fitted from `data/`. μ = 0.3055, σ = 0.5523, 4471 service requirements. Rates run from 0.27 to 1.14 arrivals/min, with the peak in period 11.
- `sim/simulator.py`: `simulate_period(...)` with the required signature and return format.
  - Capacity 8, balking at N = 8, S1 takes the queue head, S2 takes the queue tail when ≥ 5 are waiting.
  - Start rules are checked after departures and admitted arrivals, S1 then S2.
  - Same-instant ordering: departures (S1 before S2), then arrivals in order.
  - Fixed or simulated arrivals and service, residual service for customers in service at `t_start`, and `y1`/`y2`/`n_balk`, plus `events` and end `state` when `record=True`.
  - Reads only `params.json`, loaded at import. Never reads `data/`.

**Input checks (allowed by CLAUDE.md, no output validation):** Kolmogorov–Smirnov test of log service times against Normal(μ, σ): D = 0.015, p = 0.27. The lognormal fit looks adequate on this check.

**Debugging (made-up states, `tmp/check_inputs_and_debug.py`):** I traced by hand a scenario with fixed arrivals, a server-2 start at the 5-customer threshold, balking at capacity, a residual service that ends exactly at `t_start`, and a mid-period start with queue and in-service customers. The events, `y2` (1.0 by hand) and end state all matched the rules. I did not compare against the event log.

**Choices where the description leaves room (for your review):**
- Start rules run after each departure and admitted arrival. Balks don't trigger a check. If there is no event at `t_start`, nothing is checked at `t_start`.
- Balking uses N ≥ 8, which is the same as N = 8 for any valid state. An initial state with more than 8 customers raises an error.
- Residual service: the draw is clamped so X ≥ e, and U is clipped at 1 − 1e-12, to avoid numerical issues in the tail. Both only matter in extreme cases.
- `fit` uses all rows in the folder, not only days 1–15. For `data/`, that is the same set.

READY FOR REVIEW