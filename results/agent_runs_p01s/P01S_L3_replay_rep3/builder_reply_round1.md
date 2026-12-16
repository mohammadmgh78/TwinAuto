The model is built and passes my debug tests on made-up inputs. Ending with the review line as the rules require.

**Files read since my last message:** `builder/CLAUDE.md` (full, from disk), `data/history.jsonl` (first 3 lines), `data/events.csv` (first 3 lines, header check only; not used for fitting or checks). Also wrote `sim/fit.py`, `sim/simulator.py`, `tmp/check_inputs.py`, `tmp/test_sim.py`, and generated `sim/params.json`.

**Rule comparison:** `sim/` did not exist before this round, so there was no earlier model to diff. The `CLAUDE.md` on disk matches the System description I started with. I implemented every rule in *Logic* and all three *Input models* as written.

**What I built**

- `sim/fit.py`: `fit(data_dir)` reads only `history.jsonl`.
  - λ_p = arrivals in period p (including balkers) / (30 × days). Days = 15.
  - μ and σ are the MLE of the lognormal (mean and std of logs over all 4,471 service requirements).
  - Running it as a script writes `sim/params.json`.
- `sim/simulator.py`: `simulate_period(...)` is an event loop.
  - Completions are processed before arrivals at equal times, Server 1 before Server 2.
  - The Server 1 and Server 2 start rules are applied as specified.
  - Balking at 7 in system; `y1`, `y2`, `n_balk` are computed over [t_start, t_stop).
  - Records events and the end state when `record=True`.
  - Loads `params.json` once at import; never reads `data/`.

**Fitted parameters:** μ = 0.30548, σ = 0.55227. λ_p ranges from 0.271 (period 15) to 1.142 (period 11) customers per minute.

**Input checks (on recorded inputs only):**
- Service requirements vs fitted lognormal: KS D = 0.0149, p = 0.27. The family fits.
- Per-period arrival counts: variance is close to the mean in most periods, but with 15 days it is noisy. Period 3 (mean 25.6, variance 37.4) and period 6 (mean 13.4, variance 5.4) are visibly off. I did not test this formally, and I did not change the Poisson family.

**Interpretation choices to check:**
1. The start rules are not re-applied at `t_start`. The input state is taken as already consistent.
2. The Server 2 threshold is checked after the Server 1 start on the same event, so the queue count is the one left after Server 1 has taken its customer.
3. Server 2's busy time is added at service start, clipped to the window. Service durations are known at that point, so this is equivalent to adding it at completion.
4. Fixed service values are consumed only by starts, in order. Simulated values are drawn after they run out.
5. The conditional draw for an in-service customer clips U into (0, 1), so the quantile stays finite.

**Debug tests (`tmp/test_sim.py`, all pass):** balking at the 8th customer; Server 2 starts on the 6th join with 5 waiting; no Server 2 start at 4 waiting; event order at equal times; zero-remaining completion at `t_start`; NaN `y1` on an empty window; split-window consistency; random-run invariants (at most 7 in system). The conditional-draw test is weak: the customer happened to finish inside the window, so the draw's value was not checked directly.

I have not run any validation: no PIT, no KS on outputs, no event-log comparison.

READY FOR REVIEW — first build of `sim/fit.py`, `sim/simulator.py`, and `sim/params.json`.