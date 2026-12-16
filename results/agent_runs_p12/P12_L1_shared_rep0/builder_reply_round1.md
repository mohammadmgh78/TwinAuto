The model is built in `sim/`. I ran `fit.py` once on `data/` and saved `sim/params.json`. I ran `simulate_period` once on a recorded state with `record=True`, and it returned `y`, `events`, `state` and `inputs` in the required format. I did not validate outputs against the history.

**Files read since my last message:** `CLAUDE.md` (from disk), and `data/history.jsonl` (only for the single test run, which took the first recorded state with a non-empty pick queue). I did not open `data/events.csv`. Nothing outside the folder was accessed.

**What I built**

- **`sim/fit.py`**: `fit(data_dir)` reads `history.jsonl` only and returns:
  - `arrival_rates`: 16 per-minute rates, each = arrivals in period p ÷ (periods p recorded × 30).
  - `size_values` / `size_probs`: relative frequency of each observed size, pooled.
  - `pick_mu` / `pick_sigma`: mean and std of log(pick time), over all server 1 and 2 starts (ddof = 0, i.e. maximum likelihood).
  - `pack_rate`: 1 ÷ mean pack time, over all server 3 starts.
  - Running the file as a script writes `sim/params.json`.
- **`sim/simulator.py`**: `simulate_period` implements the logic as written:
  - Events are ordered by time, then pick-end server 1, pick-end server 2, pack-end, then arrivals by id. The offer loop runs once at `t_start` and after every event, until a full pass starts nothing.
  - Pickers start only when the pack queue has fewer than 4 orders. Pick and pack ends are not recorded as events, per the interface.
  - In-progress services use the `total`/`elapsed` rules. Lognormal conditioning uses `ndtr`/`ndtri`.
  - `params.json` is loaded once at import. All randomness goes through `rng`.

**Choices I made where the description left room**

- Generated arrivals are drawn as a Poisson process on `[t_start, t_stop)` only, numbered from `next_id + 1`. Sizes are drawn at arrival.
- Fixed arrivals before `t_start − 1e-6` are skipped, and those at or after `t_stop − 1e-6` are not processed.
- Same-instant ordering uses exact time equality with the priority tie-break. The 1e-6 tolerance is used only for window boundaries.
- For `state['servers']`, `q` is the time the order joined the queue it came from (pick arrival for pickers, pack join time for the packer).
- `y4` integrates the pick-queue length from the end of the initial offer loop at `t_start`, so instant starts at `t_start` do not contribute.

READY FOR REVIEW