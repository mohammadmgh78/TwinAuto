The model is built in `sim/` and is ready for review. I read `CLAUDE.md` from disk and implemented every rule and input model in the System description. This was the first build, so there was no earlier version to diff against.

**Files read since my last message:** `CLAUDE.md` (read directly from disk). `data/history.jsonl` was read by `sim/fit.py` and by `tmp/input_check.py`. I did not open `data/events.csv`.

**Files written:**
- `sim/fit.py`: `fit(data_dir)` returns the arrival rates per period, the lognormal `service_mu` and `service_sigma` (MLE, divisor n), and some counts. It runs as a script and writes `sim/params.json`.
- `sim/params.json`: fitted on `data/`. Service is μ = 0.30548, σ = 0.55227 from 4,471 requirements. Arrival rates per minute run from 0.27 to 1.14, and the 15 days give the 30 × 15 divisor.
- `sim/simulator.py`: `simulate_period(...)` as specified.
- `tmp/smoke.py` and `tmp/input_check.py`: debug scripts, using made-up inputs except for the input-model check.

**How the logic is implemented:**
- Capacity 8, balking when 8 are in the system, and departures before arrivals at the same time. Server 1 departures come before Server 2's, and arrivals are processed in arrival order.
- Dispatch runs once at `t_start` and after every processed event. Server 1 takes the queue head when idle. Server 2 takes it only when idle and at least 5 are waiting, checked after Server 1's take.
- Customers in service at `t_start` depart at `t_start + (total − elapsed)`. With `total = None`, the requirement is drawn from the lognormal conditioned on exceeding `elapsed`, using inverse-CDF sampling on the upper tail.
- `y1`, `y2` and `n_balk` are computed over `[t_start, t_stop)`. The `events` and `state` outputs follow the format in the interface.

**Checks I ran (debugging only, not validation):**
- Two hand-computed cases pass: `y1` = 14.75 for a three-arrival case, and the balk and Server 2 overflow case gives 2 balks, `y2` = 1.0, and the expected final queue.
- 300 random-input trials pass the invariants: at most 8 in system, arrival counts match, and times are ordered and inside the window.
- 200 split-and-resume trials match: running `[0, 15)` then resuming `[15, 30)` from the state reproduces the full run's events and balk counts.

**Input-model check against the recorded inputs:**
- Service: a KS test of `ln S` against the fitted normal gives D = 0.015 and p = 0.27. This p-value is optimistic because the parameters were fitted to the same data. The lognormal family fits adequately.
- Arrivals: the variance-to-mean ratio per period lies between 0.4 and 1.5, which is consistent with Poisson counts over 15 days.

**Choices and guards to review:**
- The number of days is the count of distinct `day` values in `history.jsonl`.
- If a supplied `total` is smaller than `elapsed`, the remaining service is clamped to 0. The spec does not cover this case.
- If the conditional-draw tail probability underflows for a very large `elapsed`, the draw returns infinity and that customer never departs in the window. I judged this too unlikely with σ = 0.55 to handle further.
- Arrival times, service times and ids are taken from the fixed inputs exactly as given. Simulated arrivals are numbered from 0 at `t_start`.

READY FOR REVIEW