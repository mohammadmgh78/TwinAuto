The model is built in `sim/` and `sim/params.json` is fitted from the data. Note that `sim/` did not exist before, so this is a first build, not a rebuild with changes to compare.

**Files read since my last message:** `CLAUDE.md` (re-read from disk), `data/history.jsonl` (read by `sim/fit.py` and by one service-time check; `data/events.csv` was not read).

**Rule check.** I re-read CLAUDE.md from disk and built from its System description. Every rule is implemented as written:
- Queue ordered by arrival; a free agent is always taken lowest-numbered first; arrivals join the queue only when all agents are busy.
- Freed-agent rule in order: Standard waiting ≥ 5 min (earliest Standard), then earliest Premium, then earliest Standard.
- Same-instant order: departures by agent number, then arrivals with Premium first.
- Starting from a state, zero-remaining departures happen at `t_start`; in-service customers without a known requirement use the conditional lognormal draw (input model 5).

**What I built**
- `sim/fit.py`: `fit(data_dir)` reads `history.jsonl` only. It gives per-period Poisson rates (arrivals ÷ (days × 30)) and lognormal `mu`, `sigma` (ln-values, divisor n). Running it on `data/` gave 15 days and 4574 service requirements, with `mu` ≈ 0.9887 and `sigma` ≈ 0.4696.
- `sim/simulator.py`: `simulate_period(...)` as specified, with an event heap. `params` falls back to `sim/params.json`, which is loaded once at import; no data files are read at call time.
- `sim/params.json`: the fitted parameters.

**Checks I ran (debugging only, not validation)**
- `tmp/debug_sim.py` runs a hand-built scenario. At t=10 the agents pick the Standard customer who waited 10 min, then the Standard who waited 7 min, then the earliest Premium, as the rules require. The recorded y1 = 9.5 and y2 = 8.5 match my hand calculation. The random-run and window-run checks also pass.
- Service-time fit: a KS test of ln(service) against the fitted normal gives D = 0.0072, p = 0.97, with skew ≈ −0.01. The lognormal family fits the recorded service times well.

**Choices I made where the description was silent**
- If only one arrival type is fixed and the other is simulated, arrivals are numbered 0, 1, 2… in time order from `t_start`. When both are fixed, ids are positions in the whole-period list.
- "Number of days" in the fit is the count of distinct `day` values in the history.
- Ties between a Premium and a Standard arrival at the same instant are resolved Premium-first; ties between same-type arrivals keep list order.
- A zero-length service that starts and ends at the same instant is handled by the same heap ordering, so it is processed as a departure before any arrival at that instant.

READY FOR REVIEW