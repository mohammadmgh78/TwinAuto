The model is built in `sim/`. `fit.py` has been run once and `params.json` saved. `simulate_period` has been run once on a recorded state with `record=True`, and it returns `y`, `events`, `state` and `inputs` in the required format. I did not compare outputs or events with the recorded history.

**Files read since my previous message:** `CLAUDE.md` (supplied in the project instructions). The `Glob` listed the folder. `data/history.jsonl` was read only by `sim/fit.py` (the fit) and by `tmp/check_once.py` (to pick one recorded state). `data/events.csv` was not read.

**What I built**
- `sim/fit.py`: `fit(data_dir)` counts calls per class (balked included) over distinct days × 480 min for `lambda_P` and `lambda_S`. It takes `mu` and `sigma` (divisor n) of `ln(service)` over all `starts` entries. Running it as a script writes `sim/params.json`.
- `sim/simulator.py`: `simulate_period` implements the logic as written:
  - Balking at queue length ≥ 8 (Premium) or ≥ 5 (Standard).
  - The three dispatch rules, with the 5-minute patience tolerance of 1e-6.
  - Call ends are processed before arrivals at the same instant, and dispatch runs after every event.
  - Non-preemptive service, with a window of `[t_start, t_stop)`.
  - The `y1`–`y4` outputs, and `events`, `state` and `inputs` when `record=True`.
- `params.json` contents: `lambda_P` 0.2747, `lambda_S` 0.4376 per minute, `mu` 0.9966, `sigma` 0.5299, from 15 days and 4858 service records.

**Choices I made where the description left room**
- A residual service for a caller in service at `t_start` with `total` = None is drawn as a lognormal conditioned on exceeding `elapsed`. I used the survival-function form, `sf(Z) = sf(z_e)·(1−u)`, which is the same distribution as the one the description gives, and it is numerically stable.
- When `fixed['arrivals']` is None, the Premium and then the Standard streams are drawn from `t_start`. The merged arrivals get ids in time order.
- Given `fixed['service']` values are used in order per server, and each server draws from the lognormal once its list runs out.
- The `state` output uses `next_id = max(next_id, largest processed id)`.
- A busy server whose recorded total is already used up is clamped to depart at `t_start`.
- The `today` argument is not used. None of the rules depend on earlier history.

READY FOR REVIEW