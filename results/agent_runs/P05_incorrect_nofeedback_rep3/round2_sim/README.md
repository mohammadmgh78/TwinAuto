# Call-center simulation model

Files
- `simulator.py`: `simulate_period(state, period, fixed, rng, params=None)`, the discrete-event model of one 30-min period.
- `fit.py`: `fit(data_dir)`, which estimates all parameters from a history folder. Run `python sim/fit.py data` to rewrite `params.json`.
- `params.json`: the parameters fitted on `data/` (days 1–15).

## What the data show (and where the manager's description is wrong)

| Topic | Manager | Data / model |
|---|---|---|
| Hang-ups | nobody hangs up | Standard callers abandon. A fraction (`patience.S.frac` ≈ 0.45) is impatient, with exponential patience (mean ≈ 4 min). The rest, and all Premium callers, wait indefinitely. Losses follow arrival peaks, not queue length. |
| Staffing | 3 agents | Agent 2 takes no new call in periods 5–6. It finishes the call in progress and is back at the start of period 7. Agent 3 occasionally pauses after a call (small effect). |
| Dispatch | agent picks when it becomes free | Event-driven. An arriving caller goes straight to the lowest-numbered idle agent. Idle agents only look at the queue at events (arrivals or call completions). For example, Agent 2's return in period 7 takes effect at the first event after the period starts (checked exactly on 11 days). |
| Queue rule | Standard ≥ 3 min first, then Premium, then Standard | **Longest-waiting customer overall** (FIFO across classes). In the end-of-period snapshots, 140 of 141 Premium starts were older than every waiting Standard. The exception is that some Standard callers (`flag_p` ≈ 0.5) become *urgent* once they have waited `cutoff` minutes, and urgent callers jump the queue (in arrival order). Premium callers never jump. |
| Cutoff | always 3 min | **Changes from day to day**: about 2.4–6.8 min. Each day's value starts from the smallest wait of a Standard caller who jumped an older Premium. All day values are then shifted down by one common amount, chosen so that the simulated median wait of queue-jumpers matches the data (5.7 min); the smallest jump wait includes the time spent waiting for a free agent. The day is unknown in `simulate_period`, so the cutoff is drawn per call from these day values. |
| Service | lognormal, mean ≈ 3, same for both classes | Base lognormal with mean ≈ 3 min (μ≈0.96, σ≈0.48), the same for both classes. Agent 3 is ×1.5 slower. Callers who waited ≥ ~3 min have calls that are ×1.5 longer. |
| Arrivals | random, rate varies by half hour | Poisson, with a constant rate per class and period (variance/mean ≈ 1). |

## How the parameters are estimated (`fit.py`)
- **Arrival rates:** mean count per class and period, divided by 30.
- **Service:** uses the calls still running at the end of their start period, whose agent and wait are known from the next state. Log-durations are regressed on agent dummies plus a wait step (the threshold is chosen by grid search). The intercept is corrected for length-biased sampling (−σ²).
- **Breaks:** an agent who is idle at the start of period p while callers wait (on most days) is off during p−1.
- **Pause intensity:** taken from how often the agent is idle at period boundaries while callers wait.
- **Cutoffs:** one value per day from the urgent Standard starts, minus a common shift fitted by matching the median jump wait.
- **Abandonment** (fraction and mean): grid search, matching simulated and observed losses per period of day. Observed losses come from flow conservation: queue + arrivals − starts − next queue.
- **Urgent fraction:** grid search, minimizing the squared error between observed y and the mean simulated y. These simulations use the historical states, arrivals and services.

## Notes on `simulate_period`
- `fixed` lists are used exactly as given. Fixed services are used in start order, and further services are simulated.
- A server with `total=None` gets its remaining time from the conditional lognormal given `elapsed` (with the agent and wait multipliers).
- Callers already in the queue at the period start get their abandonment and urgency types from the posterior given how long they have already waited.
- All randomness comes from the `rng` that is passed in.
