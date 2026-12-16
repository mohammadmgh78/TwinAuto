The model is built in `sim/`, and the hand-worked tests pass. I did not validate it against the history, per the rules.

**CLAUDE.md check:** I re-read `CLAUDE.md` from disk. There was no existing model in `sim/`, so there were no differences to fix. The System description I built from is the one on disk now.

**Files read since my previous message:** `CLAUDE.md`. I also listed the builder folder. The fit code reads `data/history.jsonl` when run. I did not open `data/events.csv`.

**Files written:**
- `sim/fit.py`: `fit(data_dir)` gives per-period arrival rates `λ_p = N_p / (D × 30)` and `μ = n / Σ service`. Running it as a script writes `sim/params.json`.
- `sim/simulator.py`: `simulate_period(...)` as specified, with `record=True` returning events and the end state.
- `sim/params.json`: generated from `data/`. It gives D = 15 days, μ ≈ 0.6343/min, and λ_p ranging from 0.27 (period 0) to 1.14 (period 11).
- `tmp/test_sim.py`: debugging checks only.

**Checks run:**
- Hand-worked scenario (arrivals at 1–9, all services 10, window [0, 17)): the events, the balk at t=9, `y1 = 12`, `y2 = 11/17`, and the end state all match the values I worked out by hand.
- Start state with ids missing, and a customer in service with `total` unknown: runs and gives ordered events.
- 200 random runs: time is ordered, the system never holds more than 8 customers, and the end state is consistent.

**Interpretation choices** (for you to redirect):
- At a given instant, Server 1's departure and its start rule are handled before Server 2's, and each departure's rule runs immediately. Zero-length services that start at `t` are handled before arrivals at `t`.
- Remaining service for customers in service at `t_start` (with `total` unknown) is drawn in the order Server 1, then Server 2, before any arrivals are drawn.
- Simulated arrivals are generated up front from `rng`.
- If `total − elapsed` is negative in an input state, it is clamped to 0. The description doesn't cover this case.
- D is the number of distinct days in `history.jsonl`.

READY FOR REVIEW