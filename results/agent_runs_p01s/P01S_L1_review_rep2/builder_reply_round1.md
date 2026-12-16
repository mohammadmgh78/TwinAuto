The model is built in `sim/` and I've checked that it runs and follows the rules. The fitted parameters are in `sim/params.json`.

**Files read since my last message:** `CLAUDE.md` (re-read from disk), `data/history.jsonl` (first 1500 bytes, plus full read by `fit()`). I did not open `data/events.csv`.

**CLAUDE.md check:** this is the first build, and `sim/` did not exist, so there was no earlier model to diff against. I built every rule from the System description as written. The only rules I compared against are the Logic section (capacity 8, balking, S1 check on completion and join, S2 check on completion and join with at least 5 waiting, same-instant ordering, outputs) and the Input models section (rate per period, lognormal shared by both servers, conditional draw for in-service customers).

**What I built**
- `sim/fit.py`: `fit(data_dir)` estimates the arrival rate per period as arrivals divided by minutes observed (records × 30), so it does not assume every day is present. It estimates the lognormal μ and σ by maximum likelihood (mean and population std of log service) over all services. Running it as a script writes `sim/params.json`.
- `sim/simulator.py`: `simulate_period(...)` is a discrete-event engine with the required interface. It loads `params.json` once at import, reads no data at call time, and uses only the supplied `rng`.
- Current parameters: μ = 0.3055, σ = 0.5523, and λ_p between 0.27 and 1.14 customers per minute.

**Checks I ran (in `tmp/`, on made-up inputs and on recorded inputs only)**
- A hand-traced 7-arrival example matches: Server 2 starts at t=5 when the fifth customer joins, and y1 = 14 and y2 = 10/30.
- 300 random periods: no arrival above capacity 8, no balk below capacity, and every Server 2 start has at least 5 waiting. The recorded state matches the walked state.
- Split-window test: running [0,13.7) and then [13.7,30) from the returned state gives the same event sequence as one full run, over 200 seeds.
- A customer with total 3.0 and elapsed 0.5 departs at 2.5, and a customer with zero remaining departs at t_start.
- Input-family checks: the lognormal KS on 4471 recorded services gives p = 0.27. Within-period interarrival KS against exponential gives p ≥ 0.08 in all 16 periods. The families look acceptable on the recorded inputs. I did not compare any simulated outputs with history.

**Choices I made where the description was silent**
- A zero-length service starting at an instant is treated as a completion at that same instant. This is an edge case.
- `y2` is NaN for a zero-length window. `y1` is NaN when nothing departs.
- Fixed arrival lists are assumed to be sorted by time, as recorded.
- A conditional draw for an in-service customer uses `ndtri` on a uniform on (F(e), 1). If F(e) rounds to 1 for a very large elapsed time, the draw is numerically unstable.

READY FOR REVIEW — first build of `sim/fit.py`, `sim/simulator.py`, and `sim/params.json`, with debug scripts in `tmp/`.