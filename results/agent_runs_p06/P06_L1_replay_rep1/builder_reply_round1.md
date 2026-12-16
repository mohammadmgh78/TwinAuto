The model is built in `sim/` and debugged on made-up inputs. Nothing has been validated against the history, as the rules require.

**CLAUDE.md check:** I re-read `CLAUDE.md` from disk before building. The `sim/` folder did not exist, so there was nothing to reconcile. I built from the System description, which matches the copy I was given.

**Files read since my last message:** `CLAUDE.md` (from disk). `data/history.jsonl` was read by `sim/fit.py` and by one KS check, both to estimate parameters and check the service input. I did not read `data/events.csv`.

**What I built**
- `sim/fit.py`: `fit(data_dir)` estimates the 2×16 arrival rates (count ÷ 30 min × number of distinct days) and the lognormal `mu`, `sigma` (MLE on the logs of all recorded service times). Running it as a script writes `sim/params.json`. Fitted on `data/`: 15 days, 4,574 service records, mu = 0.98872, sigma = 0.46956.
- `sim/simulator.py`: `simulate_period(...)` with the logic as written: freeing rule with the `>= 5` Standard check, Premium before Standard, completions (agent 1→3) before arrivals at equal times, `[t_start, t_stop)` windowing, NaN when no starts, and `record=True` returning events and end state.
- `tmp/debug_sim.py`: 22 checks on made-up inputs, all passing. They cover hand-computed waits, the freeing-rule priorities, the exact-5-minute case, event order at equal times, and a split run (0–14, then 14–30) matching a single run in events and end state.

**Checks I ran on the inputs**
- Service: KS test of the fitted lognormal against the recorded service times: D = 0.0072, p = 0.97. It fits well.
- Arrivals: I did not run a Poisson check on the arrival inputs.

**Choices I made where the description was silent**
- If only one arrival list is fixed, the other is simulated, and the ids of arrivals from `t_start` on are numbered 0, 1, 2… in merged time order. If both are fixed, the ids are positions in the whole period's merged list.
- Zero-length services that start and end at the same instant are handled by processing completions at time t in agent order until none remain at t.
- The conditional lognormal draw is computed through the normal survival function. This is the same formula, just numerically stable.
- `sigma` uses the MLE divisor (n), not n−1.

READY FOR REVIEW — first build of `sim/fit.py`, `sim/simulator.py`, and `sim/params.json`. Nothing was changed relative to a previous model, since none existed.