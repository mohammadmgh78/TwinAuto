The model is built and passes the smoke tests. Here's the summary.

**Files read since my previous message:** `CLAUDE.md` (from disk, at the start of this build). `data/history.jsonl` was read by `sim/fit.py` to estimate parameters. I did not open `data/events.csv`, and I did not open anything outside this folder.

**Rebuild check:** `sim/` did not exist before, so this is the first build. I compared the System description line by line against the code. Its *Logic*, *Input models* and *Interface* sections are all implemented as written. Two examples: "If SH exists and its waiting time is at least 5 minutes, take SH" is `SWITCH_WAIT = 5.0` in `simulator.py`, and "μ is the mean and σ the standard deviation of the logarithms" is `mu = logs.mean()`, `sigma = logs.std(ddof=0)` in `fit.py`.

**What I built**
- `sim/fit.py`: `fit(data_dir)` estimates the Poisson rates per type and period (arrivals ÷ (15 days × 30 min)) and one pooled lognormal (μ, σ by MLE). It runs as `python sim/fit.py [data_dir]` and writes `sim/params.json`.
- `sim/simulator.py`: `simulate_period(...)` as specified. It is a three-agent discrete-event loop with the departures-then-arrivals order, the selection rule, fixed or simulated inputs, the conditional remaining-service draw, and the `[t_start, t_stop)` window. With `record=True` it returns events and the end state.
- Fitted values: 15 days, 4,574 service requirements, μ = 0.9887, σ = 0.4696. Per-period rates are in `sim/params.json`.

**Choices I made where the description was silent**
- **Customer ids:** if both arrival lists are fixed, the id is the position in the whole period. Otherwise simulated arrivals are numbered 0, 1, 2, … from `t_start`. A mixed case (one list fixed, one simulated) follows the second rule.
- **Initial state:** one dispatch pass runs before the step-1 departures at `t_start`. A zero-length service that starts at an instant can depart at that same instant.
- **Fixed service:** requirements are consumed only by customers who start at or after `t_start`. Customers already in service at `t_start` do not consume one.
- **Conditional draw:** U is drawn on (F(e), 1), and the upper bound is clipped to avoid an infinite draw.

**Smoke tests** (`tmp/smoke.py`, made-up inputs only): basic flow, both selection-rule branches (wait 7 → Standard; wait 4 → Premium), conditional remaining service, window boundaries (an arrival before `t_start` is skipped, one at `t_stop` is not processed), and 200 unconstrained runs with time-ordered events and nothing past `t_stop`. All behaved as the description says. I did not compare any output with the history, and I did not compute any validation statistics.

READY FOR REVIEW