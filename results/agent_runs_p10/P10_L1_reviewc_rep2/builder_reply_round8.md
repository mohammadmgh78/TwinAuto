The rebuild is done. Only `sim/fit.py` changed, because every line in "Changes from the previous version" concerns the fit sources and the service-time estimator. `sim/simulator.py` is untouched, since none of those lines describe simulator logic.

**Files read since the start of this session**
- `CLAUDE.md` (from disk)
- `sim/fit.py`
- `sim/simulator.py`
- `data/history.jsonl`: read by a `head` command (the first line) and by `tmp/run_once.py`

**Changes to `sim/fit.py`**
- **Time basis:** the time from the day start is `30 x period + time` when `events.csv` has a `period` column, otherwise `time`. An event's period is `int(t_day // 30)`. New helpers `_t_day` and `_period_of` do this.
- **Job type:** taken from the `type` column of the `arrive` events in `events.csv` if the column exists. Otherwise it comes from the arrivals in `history.jsonl`, keyed by (day, id).
- **Number of days:** the distinct `day` values in `events.csv`.
- **Input model 1:** arrival counts come from the `arrive` events in `events.csv`, binned by period computed from the day-start time. Rates are still arrivals divided by (days × 30).
- **Input model 2:** the type probabilities are computed over the `arrive` events of `events.csv`, using the type lookup above.
- **Input model 3:** the estimator is a new right-censored lognormal MLE, `_fit_lognormal_censored`, using `scipy.optimize.minimize` (L-BFGS-B, sigma bounded below by 1e-6). It starts from the mean and standard deviation of the log times of completed repairs. Completed repairs use depart minus start from `events.csv`. Repairs with no depart event are right-censored at `480 - start`.
- **Output per class:** `n` (all repairs used), the new `n_censored`, `mu` and `sigma`.
- `history.jsonl` is now read only for the job-type fallback.
- The `__main__` block, the constants (plus a new `DAY_MIN = 480`), and `_service_class` are unchanged apart from the new imports (`minimize`, `norm`).

**Fitted parameters** (`sim/params.json`, saved by running `sim/fit.py` on `data/`)

| Class | n | censored | mu | sigma |
|---|---|---|---|---|
| A | 484 | 4 | 2.01134 | 0.46945 |
| B | 322 | 7 | 2.37657 | 0.46302 |
| C | 268 | 3 | 1.64138 | 0.47665 |
| B3 | 171 | 5 | 2.68258 | 0.88677 |

Type probabilities are A 0.3868, B 0.3995, C 0.2137.

**Simulator check**
I ran `simulate_period` once on the first recorded state (`tmp/run_once.py`, `record=True`, fixed inputs `None`, seed 12345). It returned `y`, `events`, `state` and `inputs` in the required format. The single run gave `y = (0, 0, 0, 0)` with three events. I did not compare this with the recorded outputs.

READY FOR REVIEW — rebuilt `sim/fit.py` for the fit sources (time basis, job type, number of days, arrivals) and the censored-MLE service estimator with `n_censored` added. `sim/simulator.py` is unchanged. `sim/params.json` was regenerated.