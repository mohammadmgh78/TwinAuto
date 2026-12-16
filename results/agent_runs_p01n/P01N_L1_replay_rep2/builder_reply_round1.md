The model is built in `sim/` and the debug checks pass. READY FOR REVIEW.

**Files read since my previous message:** `CLAUDE.md` (from disk, at the start of this build); `data/history.jsonl` (read by `sim/fit.py` and `tmp/check_inputs.py`, and one line printed to look at the format). I did not open `data/events.csv`.

**CLAUDE.md check:** `sim/` was empty, so this is the first build and there were no earlier differences to update. The on-disk `CLAUDE.md` matches the System description I had in context. I compared the Logic (L1 admission with N ≥ 8 balks, L2 FCFS, L3 Server 1 rule, L4 Server 2 rule with 5 waiting, t_start checks, same-instant order S1 dep → S2 dep → arrivals by id, service timing, window `t_start ≤ t < t_stop`, outputs y1/y2/n_balk, recorded state) and the three Input models (Poisson per period, lognormal service, remaining-service draw). Each is implemented as written.

**What I built**
- `sim/fit.py`: `fit(data_dir)` reads only `history.jsonl`. It returns λ_p = arrivals in period p ÷ (30 min × number of rows for period p), and the lognormal MLE (μ = mean of ln x, σ = population sd of ln x) over all recorded service times. Running it writes `sim/params.json`: μ ≈ 0.3055, σ ≈ 0.5523, 4,471 service times, 15 days.
- `sim/simulator.py`: `simulate_period(...)` with the required signature. It is a single event loop. Input-state customers keep their ids and arrival times, and remaining service is drawn only when `total` is None, using the conditional draw from input model 3. Fixed arrivals are used as given, with ids by position, and skip any before `t_start`. Fixed service is consumed in order by customers who start at or after `t_start`. Simulated arrivals come from exponential interarrivals on `rng`.
- `tmp/test_sim.py`: hand-checked cases (basic S1 service, balk at 8, S2 threshold at 5, input-state departure at t_start, customer still in service at t_stop, events at t_stop excluded, invariants on random runs for all 16 periods). All pass.

**Interpretation choices to confirm**
1. At t_start, departures due exactly at t_start are processed first (each triggers its own server's rule). Then the S1 and S2 rules are applied once. Arrivals at t_start come after that.
2. A departure triggers only its own server's start rule. An arrival triggers S1 then S2.
3. Service time (MLE) uses the population standard deviation (ddof = 0).
4. Arrival rates use observed minutes = 30 × rows for that period, so a missing period would be an error, not a zero rate.
5. For a remaining-service draw I clamp `total` to at least `e`, and I clip U away from 0 and 1 to keep ndtri finite. This only matters in numerical edge cases.

**Input checks (recorded inputs only; not output validation):**
- Service: lognormal KS D = 0.015, p = 0.27. The family fits.
- Arrivals: per-period count dispersion is 0.40–1.52 across 15 days, consistent with Poisson given the small sample. Within-period arrival-time uniformity p-values are all ≥ 0.084. The family fits.

**Not done:** I did not run the simulator against the history, compare its events or outputs with `events.csv`, or run any output goodness-of-fit. That is left to the validation team.

READY FOR REVIEW