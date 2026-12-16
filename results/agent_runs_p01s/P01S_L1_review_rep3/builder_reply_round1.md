The model is built in `sim/` and is ready for review. It is not validated against the history; that is the validation team's job.

**CLAUDE.md check:** I re-read `CLAUDE.md` from disk before building. The System description matches the copy I started with, and `sim/` and `tmp/` were empty, so there was nothing to reconcile. I implemented each rule as written:
- "At most **8 customers** may be in the system" (logic, Entities and capacity) → `CAPACITY = 8`, balk if `len(queue) + busy ≥ 8`.
- "at least **5 customers are waiting**" (Server 2) → `OVERFLOW_THRESHOLD = 5`, one start per check.
- "all departures, Server 1 before Server 2" (Order of processing) → departures at an instant processed before arrivals.
- "`F⁻¹(U)`, draw `U` uniformly on `[F(e), 1)`" (item 3) → `_draw_conditional_total`.

**Files read since my last message:** `CLAUDE.md` (full, from disk); `data/history.jsonl` (first two lines only, to check the format); `data/events.csv` (header and first rows only, to check the format; not used for anything else). The `tmp/input_fit_check.py` run read `data/history.jsonl` and `sim/params.json`.

**Files written:**
- `sim/fit.py`: `fit(data_dir)`. Arrival rate per period = arrivals (balkers included) ÷ (number of recorded days × 30 min). `mu`, `sigma` = MLE of the log of all recorded service requirements. Running it as a script writes `sim/params.json`.
- `sim/params.json`: fitted on `data/`. `mu` = 0.30548, `sigma` = 0.55227 (n = 4,471 service requirements, none dropped). The 16 per-minute rates range from 0.271 to 1.142 customers/min.
- `sim/simulator.py`: `simulate_period(...)` as per the Interface. It loads `params.json` once at import, reads no data files, and uses only the given `rng`.
- `tmp/debug_checks.py` and `tmp/input_fit_check.py`: debugging and input checks, described below.

**Debugging (made-up inputs only, not against `events.csv` or the history):** all checks pass.
- Rule invariants on 300 random periods and 50 heavy-load periods: FCFS, Server 1 and Server 2 start conditions, capacity 8, balk only at 8, `n_balk` equals the number of balk events.
- Server 2 starts exactly when 5 are waiting; the 9th simultaneous arrival balks.
- A departure and an arrival at the same instant: the departure is processed first and the arrival is admitted.
- Splitting at t = 15 gives the same events, balk counts and end state as one run (200 cases).
- Remaining-service draws exceed the elapsed time; a customer with total − elapsed = 0 departs at `t_start`.
- `y1`, `y2` window arithmetic; simulated arrivals are numbered from 0 within the window.

**Input checks against recorded inputs only:**
- Service requirements vs the fitted lognormal: KS D = 0.0149, p = 0.27. No sign of misfit.
- Arrival counts per period (15 days each): variance/mean ranges from 0.40 to 1.52 (Poisson = 1). With only 15 observations per period, that spread is about what sampling noise gives, so I have no evidence against the Poisson assumption. This is not a validation.

**Choices I made where the description was silent:**
- `sigma` uses the MLE (divides by n, not n − 1).
- In-service customers with a given `total` where `total < elapsed` (invalid input) are clamped to depart at `t_start`.
- Zero-length services, if they ever occur, are handled by departures-first processing at the same instant.
- Simulated arrivals are generated up front from `t_start` with exponential gaps at the period's rate; the first gap is drawn afresh.

READY FOR REVIEW — first build: `sim/fit.py`, `sim/simulator.py`, `sim/params.json`. Logic and input models implemented exactly as in the current `CLAUDE.md`; no changes needed on a rebuild from this copy.