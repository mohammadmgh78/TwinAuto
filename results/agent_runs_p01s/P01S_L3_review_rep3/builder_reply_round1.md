The model is built and runs. Files read since my last message: `CLAUDE.md` (re-read from disk), and the first 3 lines of `data/history.jsonl`. I also listed the builder folder. I did not open `data/events.csv`.

**What changed against the System description:** this is the first build. `sim/` did not exist, so there was no earlier model to compare against. I implemented each rule and input model from the `CLAUDE.md` I just read.

**What I built**

- **`sim/fit.py`**: `fit(data_dir)` reads only `history.jsonl`.
  - Arrivals: one Poisson rate per period. Each rate is the arrival count in that period over all days, balks included, divided by (days × 30 min). No pooling.
  - Service: lognormal. μ and σ are the mean and population standard deviation of the log service times, pooled over all periods and days.
  - Running it wrote `sim/params.json`: μ = 0.30548, σ = 0.55227 from 4,471 service observations. The period rates range from 0.264 to 1.142 customers per minute.
- **`sim/simulator.py`**: `simulate_period(...)` with the required signature and return format.
  - Capacity 7 with balking; FIFO queue; Server 1 rule on completion and on join; Server 2 overflow rule (start only if ≥5 waiting, take the tail) on completion and on join.
  - Event order: completions first (Server 1 before Server 2), then arrivals one at a time.
  - Fixed or simulated arrivals and service, per the interface. Conditional draws for customers already in service use the lognormal conditioned on exceeding `elapsed`.
  - `record=True` returns `events` and the end `state`, including `ids` and `total`.
  - Only `sim/params.json` is read, at import.
- **`tmp/smoke.py`**: smoke tests on made-up inputs. Test 1 is hand-checked: arrivals 0–6 join, arrivals at 0.7 and 1.0 balk (n_balk = 2), Server 2 takes customer 5 at 0.5 and frees at 10.5, and y1 = 13.3 and y2 = 1/3 match a hand calculation. Test 2 runs with simulated totals and checks that the end state is consistent. I did not compare any output with the history.

**Judgment calls to check**

- The number of days per period is taken from the number of records for that period, which is 15 here.
- If a state's total is inconsistent with its elapsed time, the departure is clamped to `t_start`. The conditional draw is clamped so that the total is never below `elapsed`, which only matters in extreme tails.
- The fitted service model is not checked against the data; that is for the validation team.

READY FOR REVIEW — first build of `sim/fit.py`, `sim/simulator.py` and `sim/params.json`. Smoke tests are in `tmp/smoke.py`.