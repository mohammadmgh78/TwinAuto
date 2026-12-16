The rebuild is done. I changed only the Standard-caller choice rule, in both files.

**Files read:** `builder/CLAUDE.md` (from disk), `builder/sim/fit.py`, `builder/sim/simulator.py`, and the first line of `builder/data/history.jsonl` (read by the check script, not directly).

**What changed**

- `sim/fit.py`: removed `_choice_probabilities`, the Bernoulli `p_j` fit, its constants (`_W_LOW`, `_W_HIGH`, `_TOL`) and the `records` list that only fed it. `fit()` no longer returns `p_choice`. Arrival-rate and lognormal service fits are unchanged.
- `sim/simulator.py`:
  - `p_choice` input removed. `_STANDARD_PATIENCE` and `_W_LOW` replaced by `_PATIENCE_A = 2` and `_PATIENCE_B = 5`.
  - Rule 2 is now `w ≥ T`, where `T` is the patience of `S*`. Rule 3 (longest-waiting Premium) applies otherwise. The rule-4 random draw is gone.
  - Each Standard caller joining the queue gets `T = 2 + u·3`, drawn with `rng`. Patience is kept in a separate `patience` dict keyed by caller id, so the returned state keeps the caller format from the interface.
  - Standard callers already waiting at `t_start` get `T = w₀` if `w₀ ≥ 5`, else a uniform draw on `(w₀, 5]`. These are drawn in `(arr, id)` order before the dispatch at `t_start`.
- Unchanged: arrivals, service draws, the event loop, and the output and record logic.

**Runs**

- `python sim/fit.py data` ran and saved `sim/params.json`. It gives `n_days` 15, `mu` ≈ 0.99662, `sigma` ≈ 0.52986, and 1978 Premium and 3151 Standard calls.
- A single `simulate_period` check ran on the first recorded state with `record=True` and simulated arrivals and service. It returned `y`, `events` (38), `state` (keys `next_id`, `queue`, `servers`) and `inputs` (keys `arrivals`, `service`) in the required format. The check script is `tmp/run_check.py`.

I did not validate the model further, as CLAUDE.md asks. The `y` values from that single run are not a validation result and I did not look into them.

READY FOR REVIEW