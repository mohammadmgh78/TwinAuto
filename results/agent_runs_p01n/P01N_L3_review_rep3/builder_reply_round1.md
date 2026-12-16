I built the model in `sim/` from the System description. `sim/` did not exist before, so there were no earlier differences to update. The model was not validated, as `CLAUDE.md` requires.

**Files read since my last message:** `CLAUDE.md` (re-read from disk, same text as the copy I was given), and the builder folder listing. From `data/` I read only the first 5 lines of `history.jsonl`. `fit.py` reads all of `history.jsonl` and uses only its `arrivals` and `service` fields. I did not open `data/events.csv`.

**Files written:**
- `sim/fit.py`: `fit(data_dir)` estimates λ_p as arrivals per period (including balked) / (30 × 15 days). It estimates μ as the count of service values / their sum. Running `python sim/fit.py data` writes `sim/params.json`.
- `sim/simulator.py`: `simulate_period(...)` as specified. It implements R1, R2, the 6-in-system balking limit, the departures-before-arrivals ordering at each instant, the fixed arrival and service lists, memoryless remaining service for `total=None`, and the recorded events and end state.
- `sim/params.json`: λ_p from the data for periods 0–15 (for example period 0 ≈ 0.264/min, period 11 ≈ 1.142/min); μ ≈ 0.634/min (mean service ≈ 1.58 min), from 4,471 service values.
- `tmp/smoke.py`: a hand-checkable test. The output matched the rules by hand: Server 2 starts at the 5th waiting customer, balks occur at the 6-in-system limit, Server 1 takes the queue head on departure, and the Server 2 busy fraction and end state are correct.

**Interpretation choices** (please redirect if you meant otherwise):
- `t_start` and `t_stop` are minutes relative to the period start, the same scale as `arrivals`.
- At one instant, a departure is always processed before an arrival. If a zero-length service starts at that instant, its departure is processed before the next arrival.
- Customers in the state's queue, and any Server 1 or Server 2 customer, start service only when a rule fires. The state is used as given, so an idle server with a non-empty queue is not corrected at `t_start`.
- For a customer already in service with `total=None`, `elapsed` is measured from its service start, which is `t_start − elapsed` for state customers.
- Fixed service values are consumed only by customers who start service at or after `t_start`.

I did not run fit diagnostics against the recorded inputs.

READY FOR REVIEW — new `sim/fit.py`, `sim/simulator.py`, and `sim/params.json` implementing the System description as written.