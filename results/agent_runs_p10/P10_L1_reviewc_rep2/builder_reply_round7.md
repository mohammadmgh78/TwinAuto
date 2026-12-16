The rebuild is done. I changed only the fit source in `sim/fit.py`, as the "Changes from the previous version" subsection asks. `sim/simulator.py` is unchanged.

**What changed in `sim/fit.py`**
- **Arrival counts (item 1):** counted from the `arrive` rows of `data/events.csv`, grouped by `period`, instead of the `arrivals` field of `history.jsonl`. I kept the number of days from `history.jsonl`.
- **Service times (item 3):** each start in `history.jsonl` is matched to `events.csv` by (day, id, server). If that repair has both a start and a depart event, its service is depart minus start, both converted to day time (30 × period + time). Otherwise it is the `service` value from the `starts` record, which covers repairs still in progress at day end. The class rule (A, B, C, B3) is unchanged, as is the MLE for mu and sigma with divisor n.
- **Job types (item 2):** still counted from the `arrivals` of `history.jsonl`, which the description requires.
- Added a small `_read_events` helper and `import csv`. The module docstring now describes the new sources.

**Run results**
- `python sim/fit.py data` ran without errors and wrote `sim/params.json`. Per-class fits: A n=484, mu 2.0115, sigma 0.4681; B n=322, mu 2.3742, sigma 0.4597; C n=268, mu 1.6439, sigma 0.4800; B3 n=171, mu 2.6765, sigma 0.8800.
- `simulate_period` ran once on the first recorded state (day 1, period 0) with `record=True`, using `rng` seed 1 and no given inputs. It returned `y`, `events`, `state` and `inputs` in the required format. The `events` list had 10 entries. I did not compare outputs with the history.

**Files read**
- `CLAUDE.md` (the builder folder's own copy)
- `sim/fit.py`
- `sim/simulator.py`
- `sim/` directory listing (glob)
- `data/events.csv` and `data/history.jsonl`, read by `fit.py` when it ran. The check script also read the first line of `data/history.jsonl`.
- `tmp/check_once.py`, which I wrote for the one-off check.

READY FOR REVIEW