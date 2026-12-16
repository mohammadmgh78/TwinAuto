I built the simulator and fitting code in `sim/`, and they pass my debug tests. The model is ready for the validation team.

**Files read since my last message:** `CLAUDE.md` (re-read from disk), and the first ~900 bytes of `data/history.jsonl` to confirm its format. I did not read `data/events.csv`.

**Files written**
- `sim/fit.py`: `fit(data_dir)` reads only `history.jsonl`. It returns 16 Poisson rates (arrivals per period ÷ (distinct days × 30)) and the lognormal MLE μ, σ over all service values. Run as a script, it writes `sim/params.json`.
- `sim/params.json`: fitted on `data/`. There are 15 days, μ ≈ 0.30548, σ ≈ 0.55227 from 4471 services, and rates from 0.27 to 1.14 customers per minute.
- `sim/simulator.py`: `simulate_period(...)` as specified. It loads `params.json` once at import.
- `tmp/test_sim.py`: debug tests on made-up inputs. They are not validation against history.

**Debug results (all pass)**
- Hand-traced scenario: 10 arrivals at t=1..10 with fixed 5-minute services. The start, depart and balk events, y1, y2, n_balk and end state all match my hand trace.
- Split consistency: a run over [0,15) followed by a run over [15,30) from the recorded state gives the same events and end state as one run over [0,30).
- Initial-state handling: a server customer with total − elapsed = 0 departs at t_start, the Server 1 rule then fires, and ids default to −100/−101 and −1, −2, ….
- Server 2 does not start at t_start from a given state with 5 waiting.
- Random smoke run over all 16 periods: events are time-ordered, the capacity is never exceeded, and n_balk matches the balk events.

**Rule-by-rule check against CLAUDE.md**
This is the first build, so there was nothing to diff. Each rule was implemented as written: capacity 8, Server 1 rule, Server 2 rule at its two check moments only, departures before arrivals at the same instant (Server 1 first), the window [t_start, t_stop), and the outputs and recorded state.

**Judgment calls to check**
1. After a balk, I apply the Server 1 rule, because the spec says "after each event". The Server 2 check is not made there. This only matters if a given state has Server 1 idle with a non-empty queue at capacity.
2. For a given-state server with elapsed e = 0 and no total, I draw a standard normal Z. This has the same distribution as the spec's U-based formula.
3. Random draws happen in this order: arrivals first, then initial totals (Server 1, then Server 2), then service starts. The spec does not fix this order.
4. The recorded elapsed for a customer whose service ends exactly at t_stop is set to its total, as the spec requires.
5. `fit()` counts days as the number of distinct `day` values in the history, not a fixed 15.

READY FOR REVIEW