The model is built in `sim/` and ready for review. Its service-time family fits the recorded service times poorly, which I'm reporting rather than changing.

**Files read since my last message:** `builder/CLAUDE.md` (re-read from disk). I listed `data/` by name only. `data/history.jsonl` was read by `sim/fit.py` and `tmp/check_inputs.py` to fit parameters and check input families. I did not open `data/events.csv`. No code under `sim/` existed before, so nothing was carried over.

**CLAUDE.md check:** The file on disk matches the System description I was given. This is the first build, so there was nothing to diff. I compared the logic and input-model sections line by line against the code (lines 37–122 of the file). The main ones: capacity 6 (line 38), S2 needs ≥5 waiting (line 56), rules applied after each completion and admitted arrival with S1 before S2 (lines 61–62, 68–69), exponential service and Poisson arrivals (lines 98–105).

**What I built**
- `sim/fit.py`: `fit(data_dir)` returns `lambda_0`…`lambda_15` and `mu`. λ_p is arrivals (including balkers) divided by records × 30. μ is the count of service entries divided by their sum. Running `python sim/fit.py` writes `sim/params.json`.
- `sim/simulator.py`: `simulate_period(...)` as specified. It implements the event order, start rules, balking, the initial-state handling for waiting and in-service customers, and recording.
- `tmp/test_sim.py`: hand-traced scenarios plus 2,000 random runs checking invariants. All pass.

**Fitted values:** μ = 0.6343 (mean service 1.577 min). λ ranges from 0.27 (period 15) to 1.14 (period 11) per minute.

**Input-model check (recorded inputs only):**
- Service times: the exponential family fits poorly (KS p ≈ 0.0000, stat 0.25). The data is clearly not exponential. I kept the family as the System description requires.
- Arrival gaps per period: no clear misfit (KS p between 0.08 and 0.92). This is a rough check: it ignores the 30-minute truncation of gaps.

**Choices I made where the description was silent**
- `fit()` raises an error if a period has no records, rather than inventing a rate.
- At `t_start`, start rules are applied only when `t_start < t_stop`.
- A zero-length remaining service is processed as a completion at `t_start`, before arrivals there.
- Random draws happen in this order: Poisson arrivals, then remaining service times (Server 1 then 2), then service requirements as customers start.
- `sim/params.json` is loaded at import if it exists. If it is missing and `params=None`, the simulator raises an error.

Two of my own test expectations were wrong on first run (the simulator was right). I corrected the expectations, not the code.

READY FOR REVIEW