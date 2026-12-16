The rebuild is done. The only listed change was a clarification of the Agent 3 window at `t_start`, and the code already implemented that rule, so I changed only a comment and no logic.

**What changed**
- `sim/simulator.py` (comment above the Agent 3 window setup in `_Run.__init__`, around lines 74–82): it now states that the window depends only on the day-clock time of Agent 3's last call end, is never reset by a period start or by `t_start`, and that `today['completions']` times are period-relative, may be negative, and are compared with `t` on that scale.
- `sim/fit.py`: no change. The clarification doesn't concern the fit.

**Why no logic change**
- A free Agent 3 at `t_start` takes its window end from the last server-3 entry in `today['completions']`. Those times are already on the period-relative scale, so negative values compare correctly with `t`.
- A busy Agent 3 sets the window end when its call departs.
- Nothing resets the window at a period start, because `t_start` only seeds this one value.

**Runs**
- `python sim/fit.py` on `data/` wrote `sim/params.json`: 16 arrival rates, lognormal `service_mu` ≈ 1.0580 and `service_sigma` ≈ 0.5273, from 3,945 arrivals and 3,944 service requirements.
- `simulate_period` ran once on the first recorded state (day 1, period 0 from `data/history.jsonl`) with `record=True`, using `fixed={'arrivals': None, 'service': None}` and `np.random.default_rng(1)`. It returned `y`, `events`, `state` and `inputs` in the required format. I did not compare outputs or events with the recorded ones.
- The runner is `tmp/run_once.py`.

Files read since my last message:
- `C:\TwinAutoRuns\P09U_L1_reviewc_rep1\builder\CLAUDE.md`
- `C:\TwinAutoRuns\P09U_L1_reviewc_rep1\builder\sim\simulator.py`
- `C:\TwinAutoRuns\P09U_L1_reviewc_rep1\builder\sim\fit.py`
- `C:\TwinAutoRuns\P09U_L1_reviewc_rep1\builder\data\history.jsonl` (read by `fit.py`, and the first line read by `tmp/run_once.py`)

READY FOR REVIEW