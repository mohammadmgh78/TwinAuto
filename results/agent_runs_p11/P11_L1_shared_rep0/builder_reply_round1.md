The model is built in `sim/`, `sim/params.json` is saved, and the single `simulate_period` run returns the required format.

**Files read since my last message:** `CLAUDE.md` (already in context, and listed in the builder folder). I also looked at the first lines of `data/history.jsonl` and `data/events.csv` while checking the data layout. Neither was used to check logic. I read the whole `history.jsonl` through `fit.py` for parameters, and `tmp/run_once.py` reads it once to pick a state.

**What I built**

- **`sim/fit.py`**: `fit(data_dir)` reads `history.jsonl` only and returns:
  - `arrival_rate`: 16 per-minute rates. For each period, arrivals counted across all days divided by (days × 30).
  - `p_urgent`: share of arrivals with `cls == 'U'`.
  - `triage` and `consult`: lognormal MLE (mean and population std of log service times). Triage uses `service["1"]`; consultation pools `service["2"]` and `service["3"]`.
  - Running the file as a script writes `sim/params.json`, which I did once on `data/`.
- **`sim/simulator.py`**: `simulate_period` runs one time-ordered event loop.
  - Event order at equal times (within 1e-6): consultation ends (server 2, then 3), triage ends, arrivals.
  - Dispatch after every event: server 1 takes the earliest-`q` triage patient. Servers 2 and 3 take urgent patients first, then the earliest `q`.
  - Busy servers at `t_start` use `total` if given. Otherwise they draw a lognormal conditional on exceeding `elapsed`, by inverse CDF.
  - Arrivals are Poisson per the period's rate and classed as urgent with probability `p_urgent`. Given arrivals are filtered to the window and used as-is.
  - Given service lists are consumed in order per server, with draws from the server's distribution once they run out.
  - `y1`–`y4` are computed over `[t_start, t_stop)`. The doctor-queue integral is tracked event by event.
  - With `record=True`, returns `events`, `state` (with `elapsed` and `total` at `t_stop`) and `inputs`.

**Choices I made where the description was open**

- Triage queue order is by `(q, id)`, and the doctor queue order is by `(class, q, id)`, so ties are broken by id.
- The `next_id` in the returned state is the larger of the input `next_id` and the highest id actually processed in the window.
- `today` is not used, since none of the rules depend on earlier events in the day.

**Test run:** `tmp/run_once.py` ran `simulate_period` on the day 1, period 1 state with `record=True`, using a fixed seed. It returned `y = (0, 0, 0, 0)`, 13 events, and `state`/`inputs` in the required format. I did not compare outputs with the history, as CLAUDE.md asks.

READY FOR REVIEW