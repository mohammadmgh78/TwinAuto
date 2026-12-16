The model is built and runs. I checked the debug outputs by hand against the rules, and they match.

**Files read since my last message:** `CLAUDE.md` (re-read from disk). Glob listed the folder contents. `data/history.jsonl` was read only through `sim/fit.py` to estimate parameters. I did not open `data/events.csv`, and I did not read anything outside this folder.

**Rebuild check:** this is the first build. `sim/` did not exist, so there was nothing to compare against. I built every rule and input model from the current System description on disk.

**Files written**
- `sim/fit.py`: `fit(data_dir)` estimates the arrival rate for each period as arrivals ÷ (30 × distinct days), including balkers. It fits one lognormal (μ, σ) using the mean and ddof=0 standard deviation of ln(S) over all service values. Running it as a script writes `sim/params.json`.
- `sim/params.json`: μ = 0.30548, σ = 0.55227, 15 distinct days, 4,471 service values. λ_p ranges from 0.27 to 1.14 per minute. Per-period arrival counts are included as diagnostics.
- `sim/simulator.py`: `simulate_period(...)` implements the step order (departures, starts, arrivals), the capacity-8 balking rule, the Server 2 check (≥5 waiting, checked on its own completion, on a join while idle, or at `t_start`), fixed or simulated arrivals and service, and the conditional remaining-service draw. It returns `y`, `n_balk`, and with `record=True`, `events` and `state`.
- `tmp/debug_sim.py`: debug script on made-up inputs. It checks capacity, the Server 2 start rule, balking, and mid-period starts.

**Choices I made where the description was silent**
- Simulated arrivals are generated up to 30 minutes regardless of `t_stop`. Arrivals at or after `t_stop` are never processed.
- A remaining service time is clamped at 0 if rounding makes `total − elapsed` slightly negative.
- A Server 2 customer already in service at `t_start` counts its busy time from `t_start`.
- A busy server with no given id uses the events.csv default (−100 or −101). Idle servers report `None`.

**Debug results**
- The empty-start run gave 5 balks once the system was full, and the first Server 2 start happened at t=0.5, when the fifth customer joined. Both match the rules.
- The mid-period run with a Server 2 customer finishing at `t_start` triggered an immediate Server 2 start, as rule 3 requires.
- A simulated run for period 11 completed without error.

I did not run goodness-of-fit or output comparisons against the history, as CLAUDE.md requires. I did not check whether the lognormal family fits the service data; that is left to the validation team.

READY FOR REVIEW — first build of `sim/fit.py`, `sim/simulator.py`, and `sim/params.json`, implementing the System description as written.