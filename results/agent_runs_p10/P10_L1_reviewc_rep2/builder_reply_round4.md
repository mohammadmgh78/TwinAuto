The rebuild is done. I changed only what the "Changes from the previous version" subsection lists: service classes and the code that uses them. Nothing else in `sim/` was touched.

**What changed**

- **`sim/fit.py`**
  - Added `CLASSES = ("A", "B", "C", "B3")` and `_service_class(job_type, server)`. A type-B repair by server 3 maps to B3; all other repairs map to their type.
  - The lognormal fit now groups the `starts` records by service class instead of by type. Each class gets an MLE `mu` and `sigma` (divisor n). Class B therefore uses only Technician 2's type-B repairs, since only servers 2 and 3 can do type B. The fit still raises an error if a class has no repairs.
  - The module docstring's item 3 line was updated to match.
- **`sim/simulator.py`**
  - Added the same `CLASSES` constant and `_svc_class` helper.
  - `mu` and `sigma` are now keyed by class.
  - A new repair draws from the lognormal of its class, using the server that starts it.
  - A job already in repair at `t_start` with no given `total` uses the class of its type and server (input model 4).
  - The logic, dispatch, event recording, and the `state`/`inputs` outputs are unchanged.
- **Input model 2** is a clarification only, so it needs no code change.

**Run results**

- `python sim/fit.py data` ran and saved `sim/params.json`. The fitted service parameters are:

  | Class | mu | sigma |
  |---|---|---|
  | A | 2.0115 | 0.4681 |
  | B | 2.3742 | 0.4597 |
  | C | 1.6439 | 0.4800 |
  | B3 | 2.6765 | 0.8800 |

- I ran `simulate_period` once on the first recorded state in `data/history.jsonl`, with `record=True`, using a scratch script at `tmp/check_run.py`. It ran and returned `y`, `events`, `state` and `inputs` in the required format. I did not compare outputs with the recorded values.

**Files read since my last message:** `CLAUDE.md` (from disk), `sim/simulator.py`, `sim/fit.py`, `data/history.jsonl` (first line only, for the check run), and `tmp/check_run.py` (written by me, then run).

READY FOR REVIEW