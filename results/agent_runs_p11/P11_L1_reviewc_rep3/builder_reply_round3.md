The doctor-queue order is rebuilt as the "Changes from the previous version" subsection asks. `sim/fit.py` needed no edit, and `sim/params.json` is regenerated.

**Files read since my last message (none before this one):**
- `CLAUDE.md` (from disk)
- `sim/simulator.py`
- `sim/fit.py`
- `sim/params.json` (printed via `cat` after the fit run)
- `data/history.jsonl`: `fit.py` reads all of it; my test script read only its first line
- `tmp/run_once.py` (my test script, written and run)

**What changed**

- **`sim/simulator.py`, doctor dispatch:** the old key put all urgent patients first, then ordered by `q`. The new key puts priority patients first, ordered by earliest `q`, then non-priority patients, also by earliest `q`.
  - A new helper `_is_priority(patient, now)` returns true for `U`, and for `R` when `now − q ≥ 30` minus the 1e-6 minute tolerance from the Interface section.
  - Priority is recomputed from `now` at each dispatch, as the Logic section requires. Nothing else in the simulator changed.
- **`sim/fit.py`:** no change. The consultation fit already uses the maximum-likelihood lognormal (mean and population standard deviation of the logs), pooled across classes and periods. The changes subsection says this is a clarification and the family is unchanged.

**Runs**

- `python sim/fit.py` on `data/` saved `sim/params.json`: 16 arrival rates, `p_urgent` ≈ 0.284, triage lognormal μ ≈ 1.053, σ ≈ 0.387, consultation lognormal μ ≈ 2.190, σ ≈ 0.509.
- `simulate_period` on the first recorded state in `history.jsonl`, with `record=True`, default window, drawn arrivals and service. It returned `y`, `events`, `state` and `inputs` in the required format. The returned `y` was `(0, 0, 0, 0)`; that state had no doctor starts and an empty doctor queue. I did not check the numbers further, per the CLAUDE.md rules.

READY FOR REVIEW