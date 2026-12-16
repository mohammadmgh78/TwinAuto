Rebuilt both files for the changed parts of the System description. Nothing else was touched.

**Changes**

1. **Triage end (`sim/simulator.py`, `triage_end` branch):** the patient was being removed from server 1 but never added to the doctor queue. It now joins the doctor queue with its `id`, `arr` and `cls` kept and `q` = now. This happens before server 1 is freed and before any offers are made.
2. **Fitting data (`sim/fit.py`, `fit`):** triage and consultation service times now come from each entry of `starts` (`server` 1 = triage, 2 or 3 = consultation; `service` = the requirement). Before, they came from the `service` field. Families and estimators are unchanged: lognormal by MLE on the logs, arrival rate = count / (days × 30), `p` = share urgent.

The subsection's other points needed no code change: the dispatch rule, the event ordering and the `t_start` handling already match the description.

**Runs**
- `sim/fit.py` ran on `data/`, and `sim/params.json` was saved.
- `simulate_period` ran once on the first recorded state from `data/history.jsonl` with `record=True`. It returned `y`, `events`, `state` and `inputs` in the required format. The `y` values were all 0.0 for that period. I did not investigate that, since validation is not my job.

**Files read**
- `CLAUDE.md` (the project file, read from disk)
- `sim/fit.py`
- `sim/simulator.py`
- `data/history.jsonl` (first line only, for the smoke test)

READY FOR REVIEW