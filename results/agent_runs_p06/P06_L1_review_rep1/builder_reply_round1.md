The model is built in `sim/` and the parameters are fitted. The checks I ran were smoke tests on made-up inputs, not validation against the history.

**CLAUDE.md:** I re-read it from disk. It matches the System description I was given at the start of the session. `sim/` did not exist before this build, so there was no earlier model to diff against. I checked the code against each rule as written. Files read since my last message: `CLAUDE.md`, `data/history.jsonl` (first two lines, to confirm the field names).

**What I built**
- `sim/fit.py`: `fit(data_dir)` reads only `history.jsonl`. It returns per-period Poisson rates (`rate_P`, `rate_S`: arrivals ÷ (distinct days × 30)) and the lognormal `mu` and `sigma` (ML, divisor n). It writes `sim/params.json` when run as a script.
- `sim/simulator.py`: `simulate_period(...)` with the interface as specified. It runs the event loop with departures before arrivals at equal times, then the three-rule customer choice (Standard waiting ≥ 5, else Premium, else Standard). It records events and the end state, and loads `params.json` once at import.
- Fitted values: 15 days, 4,574 service requirements, `mu` = 0.98872, `sigma` = 0.46956. Full rate vectors are in `sim/params.json`.

**Checks run (in `tmp/`)**
- Smoke test on fixed inputs: a hand-computed case gives the expected starts, waits, and `y` (S mean 5.08). Rule 1 fires at the departures I expected.
- A mixed initial state (waiting customers, one agent with a known total and one with an unknown total) runs through and the ids come out as expected.
- The remaining-service draw gives X > e in all 20,000 draws for each elapsed value tested (0, 0.5, 3, 20), with no infinities.
- I did not check the fit against the recorded service times or arrival times.

**Interpretations I chose where the description was open**
- If only one arrival type is fixed, all arrivals from `t_start` on are numbered 0, 1, 2, … in time order, including the fixed ones. If both are fixed, ids are the position in the whole-period sorted list.
- Default server ids are −100, −101, −102 for agents 1, 2, 3 when `ids` is missing.
- Fixed service times are consumed only by customers who start at or after `t_start`.
- I did not add handling for inconsistent input states, such as a waiting customer that arrived after `t_start` (my test used one by mistake). The code accepts it silently.

READY FOR REVIEW — first build: `sim/fit.py`, `sim/simulator.py`, `sim/params.json` (fitted on `data/history.jsonl`). No prior model to compare against.