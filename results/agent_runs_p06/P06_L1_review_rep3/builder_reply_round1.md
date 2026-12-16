The model is built in `sim/` and is ready for the validation team. Files read since my last message: `CLAUDE.md` and `data/history.jsonl` (the fit and the service-time check read only its arrival and service fields).

**CLAUDE.md check:** `sim/` did not exist before this round, so there was no earlier model to compare against. I implemented the whole System description from the copy I re-read from disk. Every rule in it is implemented, and I did not use any values from the data beyond the fitted inputs.

**What I built**
- `sim/fit.py`: `fit(data_dir)` estimates the 16×2 Poisson arrival rates (per-period count ÷ (30 × days containing that period)) and the lognormal μ and σ (mean and divisor-n std of ln service, both types pooled). Running it as a script writes `sim/params.json`. It uses only `history.jsonl`.
- `sim/params.json`: 15 days, 4,574 service requirements, μ = 0.98872, σ = 0.46956.
- `sim/simulator.py`: `simulate_period` as specified. It covers the dispatch rule (rule 1 at ≥ 5 min, then Premium, then Standard), departures in agent order before arrivals at the same instant, the state-based remaining-service inversion draw, fixed arrivals and service, the `t_start`/`t_stop` window, and `record=True` output for events and end state.

**Checks I ran (on made-up inputs, in `tmp/debug_sim.py`)**
- Dispatch rules 1 and 2 pick the expected customers.
- Premium is processed before Standard at a tie, and departures come before arrivals.
- Splitting a run at t=14 gives the same second-half events as the full run.
- 200 random runs keep one customer per agent and unique start ids.
- Remaining-service draws respect `total ≥ elapsed`.
- All checks pass.
- I did not compare outputs with `events.csv` or the history, and did not run repeated simulations against the data.

**Input check:** a KS test of the recorded service times against the fitted lognormal gives D = 0.0072, p = 0.97. The mean fits too: 3.0014 observed against 3.0011 modelled. This is a check of the family against recorded inputs only.

**Choices where the description was silent (please redirect if wrong)**
- **One type fixed, the other simulated:** arrival ids are numbered 0, 1, … over the arrivals in the window. The both-fixed case uses positions in the whole-period merged list, as specified.
- **Zero service times in fixed input:** a customer that starts and finishes at the same instant is handled immediately after that arrival, not in the departure step. This only matters for zero service times.
- **Simulated arrivals:** generated only on `[t_start, min(t_stop, 30))`, so arrivals before `t_start` are not re-simulated.
- **Remaining service:** drawn for agents 1–3 in order, after the arrival draws.

READY FOR REVIEW