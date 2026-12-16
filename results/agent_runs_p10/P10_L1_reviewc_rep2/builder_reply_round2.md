The rebuild is done. I changed only the four lines the "Changes from the previous version" section names, plus one docstring line that described the old rate estimator.

**Files read since my previous message:** `CLAUDE.md` (from disk), `sim/fit.py`, `sim/simulator.py`, and `data/history.jsonl` (the whole file via `fit.py`, and its first line for the single simulator check). I also listed the names under `sim/` and wrote `sim/params.json`.

**What changed**

- **Departure and Window** (`sim/simulator.py`, completion branch): the old code appended each finished job back into the queue with `q = t`. I removed that line. The job is now dropped from its server, and the `depart` event is still recorded. The `t_stop` state is built from the queue and the busy servers only, so it no longer carries departed jobs. A job whose repair ends exactly at `t_stop` is not processed, so it stays in repair with `elapsed = total`.
- **Arrivals** (`sim/fit.py`): `lambda_p` is now the arrivals in period `p` summed over all days, divided by (number of distinct days × 30). The old code divided by the row count per period. I also updated the module docstring to match.
- **Repair time** (`sim/fit.py`): no change. The existing code already takes the MLE of `ln(service)` over every `starts` record of each type, including repairs still in progress at end of day, with divisor `n`. I kept a `x > 0` guard that skips zero-service records, because `ln(0)` is undefined. The description does not mention zero-service repairs. If you want them counted, the guard would need a different treatment.

**Runs**

- `python sim/fit.py data` wrote `sim/params.json`. Arrival rates are 0.091–0.287 jobs/min by period. Service parameters are A: μ=2.012, σ=0.468; B: μ=2.479, σ=0.654; C: μ=1.644, σ=0.480.
- One `simulate_period` call on the first recorded state, with `record=True` and no fixed inputs, returned `y`, `events`, `state` and `inputs` in the required format. Its `y` was (0, 0, 0, 0). I did not check that value against the history, as the rules require.

READY FOR REVIEW