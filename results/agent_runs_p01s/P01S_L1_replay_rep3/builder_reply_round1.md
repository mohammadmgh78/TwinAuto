Files read since my last message: `builder/CLAUDE.md` (re-read from disk at the start of this build) and `data/history.jsonl`, which `sim/fit.py` read when I ran it. I did not open `data/events.csv` and did not use it. I also did not open `data/history.jsonl` by hand.

## Build status

This is the first build. `sim/` did not exist, so there was no earlier version to diff. I built each rule from the System description as written. The rules I checked against the description are the dispatch rules, the balking cap of 8, the order of processing at the same instant, the window handling, and the outputs `y1`, `y2`, `n_balk`.

## What I built

- **`sim/fit.py`**: `fit(data_dir)` reads `history.jsonl` in that folder.
  - Arrival rates: one per period index, λp = arrivals in period p ÷ (30 × days with period p).
  - Service: lognormal MLE, pooled over both servers and all periods. μ is the mean of log(s) and σ is the MLE standard deviation of log(s) (divides by n).
  - Run as a script, it writes `sim/params.json`.
- **`sim/params.json`** (fitted from `data/`):
  - μ = 0.30548, σ = 0.55227 for the lognormal service model.
  - Rates per minute for periods 0–15: 0.264, 0.402, 0.587, 0.853, 1.091, 0.913, 0.447, 0.358, 0.404, 0.609, 0.918, 1.142, 0.944, 0.553, 0.433, 0.271.
- **`sim/simulator.py`**: `simulate_period(...)` as specified.
  - Departures are processed before arrivals at the same instant, Server 1 before Server 2.
  - Server 1 starts whenever it is idle and the queue is non-empty. Server 2 starts only when it is idle and at least 5 are waiting.
  - Remaining service for customers in service at `t_start` is drawn from the lognormal conditioned on T > e, by inverse CDF.
  - Fixed service values are used in order, and the simulator draws more from the fitted model when they run out.
  - With `record=True` it returns the events and the end state, with `elapsed` measured to `t_stop` and `total` filled in.

## Checks I ran (not validation)

`tmp/smoke.py` runs on made-up inputs only. It checks:
- events are in time order;
- no Server 2 start with fewer than 5 waiting;
- no admission above 8 in the system, and no balk below 8;
- Server 1 is never idle with a queue at the end of an instant;
- a window split at t=12 can be continued from the recorded state;
- a simulated-input run with a random initial state works;
- `y1` is NaN when no one departs.

All checks pass. I did not compare the simulator with `events.csv` or the history, and I did not run any goodness-of-fit tests.

## Choices I made where the description was silent

- If the window has zero length, `y2` is NaN.
- If a period has no days in the data, its rate is set to 0. The data has all 16 periods, so this does not arise here.
- Simulated arrivals are drawn up front for the window, and fixed arrivals are sorted by time with ties broken by id.

READY FOR REVIEW