I built the model in `sim/` from `CLAUDE.md`. This was a first build: `sim/` was empty, so there was no earlier model to diff against. I did not compare outputs with the recorded `y1`–`y4` or the recorded events.

**Files read since my last message:** `CLAUDE.md` (re-read from disk), `data/history.jsonl` (read by `sim/fit.py` and one inline input check), and `sim/params.json` (input check). I did not read `data/events.csv`.

**What I built**
- **`sim/fit.py`**: `fit(data_dir)` reads only `history.jsonl`.
  - Arrivals: one Poisson rate per type and period, as count / (days × 30 min).
  - Patience: one Weibull, fitted by censored maximum likelihood. Hang-ups give exact patience. Customers who started service after wait w give patience > w.
  - Service: one lognormal, fitted by maximum likelihood on the log service times.
  - Running the file writes `sim/params.json`.
- **`sim/simulator.py`**: `simulate_period` implements the rules as written: the three-step order at each instant, the agent-free rule with the 5-minute threshold, and the Premium-before-Standard call order. It handles fixed and simulated arrivals, patience and service, the start state, and `record=True` output.
- **`sim/params.json`** (fitted on the 15 days): Premium rates 0.13–0.45 per minute, Standard 0.27–0.62 per minute. Weibull shape 1.94, scale 6.78. Lognormal μ 0.980, σ 0.481.

**Checks I ran (in `tmp/test_sim.py`, all passing)**
- The conditional Weibull draw matches the theoretical survival curve.
- Replaying 200 simulated periods (12,281 events) confirms the agent, queue-choice, hang-up and call-order rules.
- A period run in two halves at t = 12.37 gives exactly the same events as one full run.

**Input checks (not validation)**
- Service: the Kolmogorov–Smirnov test against the fitted lognormal gives p = 0.99. Good fit.
- Arrivals: rescaled inter-arrival gaps against Exp(1) give p = 0.0001 for Premium and p = 0.02 for Standard. The Poisson-with-constant-rate-per-period family fits imperfectly. I kept it, as the spec requires, and flag it for the validation results.
- Patience: no separate goodness-of-fit check.

**Choices I made where the spec was silent**
- Customers still waiting at the end of day 15 are not visible in the data, so they are left out of the patience fit. This may bias the Weibull slightly.
- Patience that would end before `t_start` in an inconsistent start state is treated as ending at `t_start`.
- Zero-length services are handled by repeating the completion step at the same instant.
- When one arrival type is fixed and the other is simulated, arrivals are numbered 0, 1, 2… from `t_start` in time order.

READY FOR REVIEW