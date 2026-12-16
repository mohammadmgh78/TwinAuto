The model is built in `sim/`, fitted to `data/`, and passes my debug checks on made-up inputs.

**Files read since my previous message:** `builder/CLAUDE.md`, re-read from disk at the start of this build. `sim/fit.py` read `data/history.jsonl` when I ran it. I did not read `data/events.csv`, and I did not open anything outside `builder/`.

**CLAUDE.md check:** `sim/` did not exist before this build, so there was nothing to diff. I built every rule and input model from the System description as it reads on disk now.

**What I built**
- `sim/fit.py`: `fit(data_dir)` reads only the arrivals and service fields of `history.jsonl`.
  - Arrivals: one rate per period, MLE = recorded arrivals (balked included) ÷ observed minutes in that period.
  - Service: lognormal MLE on ln(s), pooled over periods and both servers.
  - Running it as a script writes `sim/params.json`.
- `sim/params.json`: service μ = 0.30548, σ = 0.55227. Arrival rates per minute range from 0.178 to 1.142 across periods 0–15.
- `sim/simulator.py`: `simulate_period(...)` as specified.
  - Event loop: completions at `t` first (Server 1, then Server 2), then arrivals at `t`.
  - Start rules: Server 1 takes the queue head; Server 2 takes the queue tail only when at least 5 are waiting, checked only when it frees up or when a customer joins.
  - Capacity 8 shared; balking and `n_balk` as specified.
  - Residual service for customers with `total=None` is drawn from the lognormal conditioned on exceeding `elapsed`.
  - `y1`, `y2`, `n_balk` are computed over `[t_start, t_stop)`; with `record=True` it returns `events` and the end `state` with ids.
  - Parameters are loaded once at import from `sim/params.json`. It reads no data at call time.

**Debugging (`tmp/debug_logic.py`, all passing)**
- Hand-made scenarios: Server 2 starts on the 5th queued arrival, balks at capacity 8, Server 1 takes the head on completion, Server 2 checks on its own completion, a Server 1 completion does not trigger a Server 2 check.
- 300 random runs: capacity, event ordering, start rules, and the recorded end state were all checked by replaying the events.
- I did not compare against the history or run any goodness-of-fit tests.

**Choices I made where the description is silent**
- Simultaneous completions at the same instant are processed in server order (Server 1, then Server 2).
- Start rules run only at completion and arrival events. An input state with an idle server and a waiting queue is not corrected at `t_start`.
- A period with no recorded arrivals gets rate 0, meaning no simulated arrivals.
- An input state with `total < elapsed` raises an error.

READY FOR REVIEW — first build of `sim/simulator.py` and `sim/fit.py`, with `sim/params.json` fitted from `data/`.