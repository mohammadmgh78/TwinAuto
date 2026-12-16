I built the simulator in `sim/` from the current `CLAUDE.md`, ran the logic checks, and it is ready for validation.

**Files read in this message:** `builder/CLAUDE.md`; a directory listing of `builder/`. The fit and the input check read `data/history.jsonl` in code. I did not read `data/events.csv`, `sim/` (it did not exist), or anything outside the folder.

**Rule comparison:** this is the first build, so there was no earlier model to diff against. I implemented each System description rule as written, with the parameter values taken from the fit:
- Logic: queue discipline, arrival and selection rules, and the 5-minute Standard threshold follow the Logic section.
- Event order: departures (agents 1, 2, 3) before arrivals (Premium before Standard) at the same instant.
- Input models: exponential services at one rate μ, Poisson arrivals per period, and remaining-service draws for customers in service at `t_start`.

**What I built**
- `sim/fit.py`: `fit(data_dir)` reads `history.jsonl` only and returns the 32 Poisson rates and μ. Running it writes `sim/params.json`.
- `sim/simulator.py`: `simulate_period(...)` is a discrete-event loop with the stated interface, including `record=True` for events and the end state.
- Fitted values: μ = 0.33318 per minute (mean service 3.00 min, 4,574 services over 15 days). Days are counted as distinct `day` values.

**Logic checks (`tmp/test_logic.py`, made-up states only):** all pass. They cover lowest-numbered idle agent, the Standard waited-6 vs waited-4 selection cases, departure before a same-instant arrival, the `t_start`/`t_stop` window with fixed ids, and the end state. Simulated-arrival runs also execute without error.

**Input check (`tmp/check_inputs.py`, recorded inputs only):**
- Service times: the exponential fit is rejected (KS D = 0.29, p < 0.001). The mean is right but the distribution is not. I did not replace it, as the rules require. This is for the collector and validation team.
- Arrival counts: variance-to-mean ratios by period are mostly near 1 but noisy with 15 days.

**Choices I made where the description was silent**
- Simulated arrivals stop at the period end (minute 30), since the rate changes there.
- If only one arrival list is fixed, the other type's ids and the fixed ids both come from a running counter from `t_start`. If both are fixed, the id is the position in the merged full-period list.
- Zero-length services depart at the same instant, before any arrivals at that instant.

READY FOR REVIEW — first build: `sim/fit.py`, `sim/simulator.py`, `sim/params.json`. Scratch tests are in `tmp/`.