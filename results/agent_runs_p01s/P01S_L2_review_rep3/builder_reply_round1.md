The model is built in `sim/` and is ready for review.

**Files read in this message:** `builder/CLAUDE.md` (re-read from disk; it matches the copy I started with), and the folder listing (`data/history.jsonl`, `data/events.csv`, `CLAUDE.md`). `history.jsonl` was read by `sim/fit.py` and `tmp/input_checks.py`. I did not open `events.csv`.

**CLAUDE.md comparison:** There was no existing model in `sim/`, so this is a first build and nothing was updated. I built each rule from the System description:
- Capacity: balk when the count in system is 8 (`simulator.py`, `arrive`).
- Server 1: takes the queue front when idle.
- Server 2: starts only with at least 5 waiting, takes the queue back; checked on its own completion and on each joining arrival.
- Processing order: completions (Server 1, then Server 2), then arrivals in order.
- Outputs: `y1` is NaN when nothing departs; `y2` is the S2 busy overlap with the window divided by window length; `n_balk` counts balks in the window.
- Inputs: Poisson arrivals with rate λ_p = arrivals / (30 × days); lognormal service fitted by MLE on ln X; remaining service drawn from the lognormal conditioned on exceeding the elapsed time (U in [F(e),1), X = F⁻¹(U)).

**What was built:**
- `sim/fit.py`: `fit(data_dir)` returns the parameters. Running it writes `sim/params.json`. Fitted values: μ = 0.3055, σ = 0.5523, 4,471 service requirements, and 15 days per period.
- `sim/simulator.py`: `simulate_period(...)` with the required signature. It loads `params.json` once at import, uses `rng` for all randomness, and records events and end state when `record=True`.

**Interpretation choices you may want to check:**
- "Number in system just before t" is read as the count after completions at time t and earlier arrivals at t have been processed. This follows the stated processing order.
- The state's servers are not dispatched at `t_start`; the state is taken as given.
- Simulated arrivals are generated lazily, one at a time, from the same rate.
- Service requirements are drawn at service start, and fixed-service entries are consumed only by customers who start at or after `t_start`.
- With the stated spec method, the remaining-service draw can degenerate for very large elapsed times, where F(e) rounds to 1. I did not add a workaround.

**Checks I ran (debugging only, not validation):**
- `tmp/debug_checks.py` on made-up inputs: no balk while not full, no arrival when full, S2 starts only with at least 5 waiting, no server double-booking, time ordering, and the window-zero edge case. All pass. The burst case gives y2 = 29/30 as hand-calculated, and a fixed-arrival case gives y1 = 16/3 as hand-calculated.
- Simulated arrival counts average 3.52 per 10-minute window against an expected 3.58.
- `tmp/input_checks.py` checks the fitted input families against recorded inputs only. Service: KS of ln X against Normal(μ, σ) gives p = 0.27, so the lognormal fits. Arrival gaps: KS against Exp(λ_p) gives p-values from 0.08 to 0.92 across the 16 periods, so the exponential fits. The check's mean gaps run slightly below 1/λ_p because the final gap to period end is not counted; this is a limitation of the check, not a model problem.

I did not compare simulator output with the history or with `events.csv`, as the rules require.

READY FOR REVIEW — first build: `sim/fit.py`, `sim/simulator.py`, `sim/params.json`. Debug and input-check scripts are in `tmp/`.