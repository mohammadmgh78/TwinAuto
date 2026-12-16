The model is built in `sim/` and smoke-tested on hand-made inputs. It is ready for review.

**Files read since my last message:** `CLAUDE.md` (from disk, at build time), and the `builder/` folder listing. The fit and check scripts also read `data/history.jsonl` (recorded arrivals and service times only) and `sim/params.json`. I did not read `data/events.csv` or use it in any way.

**CLAUDE.md:** this is the first build, and `sim/` did not exist, so there was no earlier model to diff against. The on-disk System description matches the copy I was given at the start of the session.

**What I built**
- `sim/fit.py`: `fit(data_dir)` reads `history.jsonl` only.
  - λP_p and λS_p = arrivals of that type in period p ÷ (30 × 15 days). Days are counted as distinct `day` values.
  - μ = 4,574 ÷ sum of service requirements = 0.33318 per minute (mean ≈ 3.00 min).
  - Running `python sim/fit.py data` writes `sim/params.json`.
- `sim/simulator.py`: `simulate_period(...)` implements the logic as written.
  - Agent choice: S* if it has waited ≥ 5 min, else earliest Premium, else S*. Checked only when an agent frees.
  - Same-instant order: departures by agent number, then arrivals (Premium before Standard).
  - Non-preemptive service, requirements drawn at service start from Exp(μ).
  - Events at `t_start` are processed; events at `t_stop` are not.
  - Records events and the stop-time state (`elapsed` and `total` filled in) when `record=True`.

**Interpretation choices** (where the description was open; say if you want any changed)
1. Both arrival lists given: IDs are positions among all arrivals of the period. If either type is simulated: arrivals from `t_start` on are numbered 0, 1, … in time order.
2. Fixed service values are consumed only by customers who start service at or after `t_start`. Customers already in service at `t_start` use their `total`, or draw a remaining time.
3. Initial remaining-service draws happen before any arrival draws, in agent order 1–3.

**Smoke tests** (`tmp/smoke.py`, made-up inputs only): the hand-built case gives y = (4.0, 2.8333), matching my hand derivation. Starting at t=10 from a made-up state gives (8.0, 8.5), with the 5-minute Standard override and the Premium choice both exercised. The state-at-stop and window-skipping behaviour also run cleanly. I did not compare against `events.csv` or run repeated simulations against the history.

**Input check (not a validation):** the recorded service times do not fit the named exponential family well. KS D = 0.294 against Exp(μ), p ≈ 0 (`tmp/input_check.py`). Per the rules I kept the exponential family and did not replace it. The validation team should weigh this.

READY FOR REVIEW — first build: `sim/fit.py`, `sim/simulator.py`, `sim/params.json`.