Built the model from scratch in `sim/`. `sim/` was empty, so there was no existing code to diff against.

**Files read this round**
- `builder/CLAUDE.md` (re-read from disk; it matches the copy in my context, and I compared it line by line against the implementation)
- `data/history.jsonl`, read only through `fit.py` and my input check. I did not read `data/events.csv`.
- Directory listings of `builder/`, `data/` and `sim/`

**What I built**
- `sim/fit.py`: `fit(data_dir)` reads only `history.jsonl`. It computes one Poisson rate per period (arrivals in period p over all records of p, divided by 30 minutes per record) and one exponential rate `μ` (1 / mean of all service requirements). Running `python sim/fit.py data` wrote `sim/params.json`: μ = 0.634 per minute, and λ_p ranging from 0.27 to 1.14 per minute.
- `sim/simulator.py`: `simulate_period(...)` as specified. It processes events in order (S1 completion, S2 completion, arrivals), applies the S1 then S2 start checks after every processed event, uses the S2 threshold of 5 waiting, and balks at 6 in system. It handles fixed or simulated arrivals and service, the in-service initial-state rules, and `record=True` events and end state with ids.

**Choices I made where the description was silent**
- Simulated arrivals are generated up front from `t_start` with `rng.exponential(1/λ_p)`, and are numbered 0, 1, … in order.
- Start checks run after balked arrivals too, since the rule says "after each processed event".
- `y2` is NaN if the window has zero length, and `y1` is NaN if nothing departs.

**Debugging (no validation)**
- `tmp/debug_trace.py` runs two made-up cases. In the first, 7 arrivals with fixed service of 10 give a balk at t=7, S2 starting at t=6 when the queue reaches 5, and completions at 11, 16 and 21. I checked these by hand: y1 = 14 and y2 = 10/30 are correct. The second case is a mid-window start with ids, and it runs as stated.

**Input-model check (inputs only, not outputs)**
- Service times against Exp(μ): KS statistic 0.248, p ≈ 1e-242. **The exponential family fits poorly.** I did not replace it, as the rules require.
- Within-period inter-arrival gaps scaled by λ_p against Exp(1): KS 0.024, p ≈ 0.009. This is a mild departure from the Poisson assumption.
- Scripts are in `tmp/input_check.py`.

READY FOR REVIEW