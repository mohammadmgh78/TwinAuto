The model is built in `sim/` and ready for review. Several files were read this turn, all inside the builder folder:

- `CLAUDE.md` (read from disk, as the rules require)
- `data/history.jsonl` (first two lines to confirm the format; `sim/fit.py` also reads it in full when it runs)
- `sim/fit.py`, `sim/simulator.py`, `sim/params.json` (written or re-read by my scripts)
- `tmp/test_sim.py`, `tmp/check_inputs.py` (my scripts)

I did not read `data/events.csv`.

**CLAUDE.md check:** `sim/` did not exist, so there was nothing to diff against. I built everything from the System description, which matches the copy I had at the start of the session.

**What I built**

- **`sim/fit.py`**: `fit(data_dir)` estimates the input models from `history.jsonl` only.
  - Arrival rate per period = arrivals in that period (balkers included) / (days × 30). The fitted rates are per minute.
  - Lognormal: mean and standard deviation (ddof=0, the maximum-likelihood form) of the log of all 4,471 service requirements.
  - Running the file as a script wrote `sim/params.json`: 15 days, 4,586 arrivals, the 16 period rates, log-mean 0.3055, log-sd 0.5523.
- **`sim/simulator.py`**: `simulate_period(...)` is an event-driven simulation with the signature from the Interface section.
  - Event order follows the rules: departures before arrivals at the same instant, Server 1 before Server 2.
  - Server 1 takes the front customer. Server 2 is tested only when its service ends or a customer joins, and takes the back customer when at least 5 are waiting.
  - Customers in service at `t_start` with no given total have their remaining service drawn by inversion of the conditional lognormal.
  - Output includes `events` and the end `state` (with `ids`, elapsed times and totals) when `record=True`.

**Judgment calls you may want to check**

1. The Server 1 rule is applied after every arrival, including balks. The description says "after each departure or arrival", so I read it literally. This only matters if a balk happens while Server 1 is idle with a non-empty queue, which can occur only at `t_start`.
2. Server 2 is tested only after a join (case b) and after its own completion (case a). It is not tested after a Server 1 pickup or after a balk.
3. Simulated arrivals are generated as Poisson with the rate of the period passed in, starting from `t_start`.

**Debug checks (`tmp/test_sim.py`, all pass)**

- A hand-traced scenario with 10 arrivals and a full system: the balk events, the Server 2 start at the fifth waiting customer, and y2 = 25/30 all match.
- A Server 2 scenario checking both test moments, including a case where a Server 2 completion finds only 4 waiting and does not start.
- An in-progress customer with unknown total departs at `t_start + (T − e)`.
- A zero-remaining customer departs at `t_start`, before the queue front starts service.
- 300 random runs: the 8-customer cap and event ordering hold, and end-state counts agree with the event log.

**Input-model fit check (`tmp/check_inputs.py`, recorded inputs only)**

- Service vs fitted lognormal: KS D = 0.015, p = 0.27. Fits well.
- Rate-scaled arrival gaps vs Exp(1), pooled over periods: KS D = 0.024, p = 0.009. This is a mild misfit. I did not change the family, as the rules require, and I'm leaving the judgement to the validation results.

I did not run any output-level comparison with the history.

READY FOR REVIEW — new `sim/fit.py`, `sim/simulator.py` and `sim/params.json` built from the System description; `tmp/` holds my debug and input-check scripts.