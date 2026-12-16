The model is built in `sim/` and is ready for review. I did not validate it.

**Files read since the start of this session**
- `CLAUDE.md`, re-read from disk before building.
- `data/history.jsonl`: first two lines, to confirm the format. The fit and input-check scripts also read the whole file for parameter estimation.
- I did not open `data/events.csv`, and I did not use it anywhere.

**What I built**
- `sim/fit.py`: `fit(data_dir)` returns λP_p and λS_p as (arrivals in period p over all days) / (distinct days × 30), and μ = 1 / mean of all service requirements. Running it writes `sim/params.json`.
- `sim/simulator.py`: `simulate_period(...)` implements the event loop, queue rules, fixed and simulated inputs, `t_start`/`t_stop` windows, and `record=True` output.
- Fitted values: 15 days, 4574 service times, μ = 0.3332 per minute.

**Rule-by-rule comparison**
This is the first build, so there was no earlier version to diff against. I checked each rule against the code:
- Arrivals (lines 42–43): an idle agent takes the customer, lowest number first; otherwise the customer joins the queue.
- Queue rules at departure (lines 48–50): rule 1 is the earliest Standard, taken if waited ≥ 5; rule 2 is the last Premium; rule 3 is the earliest Standard.
- Event order (line 54): departures in agent order, then arrivals in id order.
- Input models 1–4 (lines 65, 67, 69, 71): exponential interarrivals at the period rate; Exp(μ) service for new starts; Exp(μ) remaining service for customers already in service, departing at `t_start` + remaining; fixed totals depart at `t_start` + (total − elapsed).

**Choices where the description was open**
- If only one arrival type is fixed, its numbering and the simulated type's numbering start at 0 from `t_start`. If both are fixed, ids are the whole-period positions.
- For a customer in service at `t_start` with unknown total, the returned `total` is elapsed plus the drawn remaining time.
- A zero-length service starting at time t is handled as a departure at the same instant, before arrivals.
- Default ids are −1, −2, … for the queue and −100, −101, −102 for agents 1–3.
- Times in the returned state are relative to the period just simulated. The caller must subtract 30 before using it as the next period's start state.

**Tests (my debugging only, in `tmp/test_sim.py`)**
- Four hand-worked scenarios match: the queue rules, and departure-before-arrival ordering.
- 300 random states: splitting a period into two windows gives exactly the same events as one run, with fixed inputs.
- A 16-period simulated chain runs with the event invariants holding.
- Default parameters load from `params.json`.

**Input-model check (recorded inputs only)**
- Service times: the Exp(μ) fit is poor. KS D = 0.294, p ≈ 0. I kept the exponential as the description requires and did not replace it.
- Arrivals: the variance-to-mean ratio per period is 0.44–1.58, with median about 1.0. That is consistent with Poisson.

READY FOR REVIEW