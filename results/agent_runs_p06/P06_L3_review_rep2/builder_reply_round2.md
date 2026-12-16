I re-read `CLAUDE.md` from disk and rebuilt the model. The System description changed in five places, and `sim/` now matches it. The model is not validated: I only ran debug checks on made-up inputs.

**Rule and input-model comparison**

| Lines in CLAUDE.md | Previous build | Now |
|---|---|---|
| 59, 63: Standard wait test | 5 min | **3.5 min** (`WAIT_LIMIT = 3.5`) |
| 60: Premium choice | latest-arriving Premium | **earliest-arriving Premium (FCFS)** |
| 79–80: service family and fit | exponential, μ = n/Σx | **lognormal**; m = mean(ln x), s = sd(ln x), divisor n |
| 81: service draw | exponential | **lognormal(m, s)** |
| 83: in service, total None | fresh exponential remaining time | **total drawn from lognormal given X > e**: U ~ Uniform(F(e), 1), total = F⁻¹(U), end = t_start + (total − e); e = 0 is unconditional |
| 85: fixed service runs out | exponential | **lognormal** |

Lines 45–46 (event order), 51–52 (arrival rule), 75–77 (Poisson arrivals), 125–138 (state, `fixed`, `record` interface), and 68–71 (outputs) are unchanged, so the code for those is unchanged.

**Changes made**
- `sim/fit.py`: fits m and s with `statistics.fmean` and `statistics.pstdev` (divisor n). `params.json` now has `service: {m, s}` in place of `service_rate`. Fitted values: m = 0.98872, s = 0.46956, from 4574 service requirements.
- `sim/simulator.py`: 3.5-minute threshold; FCFS Premium choice; lognormal draws via `rng.lognormal`; the conditional draw for in-service customers via `scipy.special.ndtr` and `ndtri`. The remaining exponential use is the arrival gap at line 72, which the spec still requires.

**Debug checks** (`tmp/debug_sim2.py`, made-up inputs):
- At t=4, a Standard customer who has waited exactly 4 min is taken (4 ≥ 3.5). At t=4.5, the earliest Premium is taken. At t=5, the next Premium is taken.
- At t=1, the Standard customer has waited 1 min, so the earliest Premium is taken. At t=3, the Standard customer has waited 3 min and no Premium is waiting, so it is taken.
- For 200 seeds, a customer in service with unknown total and elapsed 2 gets a total above 2, and its end time is consistent with it. A fixed total of 3 with elapsed 2 departs at t=2.
- Simulated runs from an empty state keep events in time order.

**Input check (inputs only):** The lognormal fits the recorded service times well (KS D = 0.007, p = 0.97). The earlier exponential fit did not (D = 0.29). The arrival fit is unchanged.

**Choices I made where the description is silent:**
- For an in-service customer with unknown total, I set the reported `total` to the drawn F⁻¹(U), as the spec says. I guard U against 0 and 1 so ndtri stays finite.
- Ties among waiting Premium customers at the same arrival time go to the one earlier in the queue.

READY FOR REVIEW

Files read since my last message: `builder/CLAUDE.md` (from disk, this round); `builder/sim/fit.py` and `builder/sim/simulator.py` (my own files, which I edited); `data/history.jsonl` (read by `fit.py` and by my KS check on service times). I did not read `data/events.csv`.