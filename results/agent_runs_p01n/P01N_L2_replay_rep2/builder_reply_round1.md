I built the model in `sim/` and it runs. The file list is below, and the final line is the review handoff.

**Files read in this session (since the start of this message):**
- `CLAUDE.md` (re-read from disk)
- `data/history.jsonl`, read only by `sim/fit.py`, using the `day`, `period`, `arrivals` and `service` fields. I did not open `data/events.csv`.

**Rule-by-rule check against CLAUDE.md:** `sim/` did not exist before, so this is a fresh build. The on-disk CLAUDE.md matches the copy I was given at the start. Each rule is implemented in `sim/simulator.py` as follows:
- Capacity 8, balk on N = 8, balk events counted in `n_balk`: `if n_in_system >= CAPACITY`.
- S1 checked on departure from Server 1 and on join; S2 (threshold 5) checked on departure from Server 2 and on join, S1 before S2 on join: `check_s1` / `check_s2`.
- Event order (departures before arrivals, Server 1 before Server 2 at the same instant): the heap key is `(time, server)` and the loop picks departures first when times tie.
- Given-state rules at `t_start`, completion times, and the `t_stop` window: implemented as written.

**Files written:**
- `sim/fit.py`: `fit(data_dir)` returns λ_p (16 values) and μ. `python sim/fit.py data` writes `sim/params.json`.
- `sim/simulator.py`: `simulate_period(...)`, returning `y`, `n_balk`, and `events` and `state` when `record=True`.
- `sim/params.json`: μ = 0.6343 per minute (mean service 1.58 min); 15 days, 4586 arrivals, 4471 service values. The λ_p values are in the file.
- `tmp/debug_sim.py`: rule and consistency checks on made-up inputs. It passes. It checks capacity, S1/S2 start rules, balk only at N = 8, time ordering, and that running a period in two halves via the returned state matches one full run. It does not compare against history.

**Choices I made where the description was silent:**
- Customers in service at `t_start` with `total` None get their remaining time from the exponential draw. They do not consume the `fixed['service']` list.
- The S1/S2 checks at `t_start` run before the events at `t_start`, in that order, and only when `t_stop > t_start`.
- For a customer in service with `total` None, the reported `total` is elapsed time plus the drawn remaining time.
- Simulated arrivals are generated up to minute 30 whatever `t_stop` is, as the description says.
- `n_days` is the number of distinct `day` values in `history.jsonl`. Service values are taken only from the `service` lists, so customers already in service at the start of a period are not counted twice.

I did not check the fitted inputs against the recorded arrival or service times, and I did not run any validation. Leaving that to the validation team, as CLAUDE.md asks.

READY FOR REVIEW — Model built from scratch in `sim/` (`fit.py`, `simulator.py`, `params.json`). Rules and input models follow the System description as written. No prior `sim/` code was reused.