The rebuild is done. Only input model 1 (arrivals) changed, as the "Changes from the previous version" subsection lists.

**Files read since my last message:** `CLAUDE.md` (from disk), `sim/fit.py`, `sim/simulator.py`. I also wrote `tmp/run_once.py` and read `data/history.jsonl` (first line only, through that script).

**What changed**

- **`sim/fit.py`**
  - New helper `_fit_shapes` computes `k_{c,p}` for each class and period. It uses the daily call counts over the distinct days, with days that have no calls counted as 0. `m` is the mean and `v` the sample variance (ddof=1). `k = m²/(v − m)` if `v > m`, otherwise infinite.
  - `fit()` now counts calls per (day, class, period) and returns `k_P` and `k_S` (16 values each).
  - Infinite shapes are stored as `null` so that `params.json` is strict JSON. Shapes are also `null` if there is only one day, since the variance is undefined then.
  - `lambda`, patience, and service fits are unchanged. The module docstring's arrivals line is updated to match.
- **`sim/simulator.py`**
  - `simulate_period` reads `k_P` and `k_S` from the `params` it is given, so an explicitly passed `params` dict is honoured.
  - When arrivals are simulated, it draws `G ~ gamma(shape=k, scale=1/k)` once per class for the period (`G = 1` if `k` is infinite). The class rate is then `lambda × G`, and the exponential draws use that rate.
  - `G` is drawn only when arrivals are simulated, not when `fixed['arrivals']` is given. The draw order is: both `G`s first (P, then S), then the exponential draws.

**Runs**

- `python sim/fit.py data` ran and saved `sim/params.json`. There are 15 days, 1978 Premium and 3151 Standard calls, and 4858 service records. `patience_a` is 2.0 and `patience_b` is 5.0.
- `simulate_period` ran once on the first recorded state (day 1, period 0) with `record=True`, using `rng = default_rng(1)`. It returned `y`, `events` (46 entries), `state` (keys `next_id`, `queue`, `servers`) and `inputs` (keys `arrivals`, `service`) in the required format. I did not compare outputs with the recorded values.

READY FOR REVIEW