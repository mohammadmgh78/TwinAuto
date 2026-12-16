I built the simulator in `sim/` and it passes my debug checks. Validation is left to the validation team.

Files read since my last message: `CLAUDE.md` (from disk, in full), and the first two lines of `data/history.jsonl` to confirm its format. I did not open `data/events.csv`. Files written: `sim/fit.py`, `sim/simulator.py`, `sim/params.json`, `tmp/smoke_test.py`.

**Rule comparison:** this is the first build and `sim/` was empty, so there were no earlier logic or parameter differences to update. I built from the System description as read from disk just now. The key lines are: Rule B 1 "`t minus his arrival time is at least 5.0`", Rule B 2 "`the Premium customer with the latest arrival time`", Rule B 3 "`the Standard customer with the earliest arrival time`", the same-instant order "`first all departures, in increasing order of agent number`", and the input models (Poisson piecewise-constant arrivals, one exponential μ for service).

**What I built**
- `sim/fit.py`: `fit(data_dir)` reads only `history.jsonl`. λP(p) and λS(p) are the arrival counts per period divided by (days × 30). μ = number of service durations ÷ their sum. Running it as a script writes `sim/params.json`.
- `sim/simulator.py`: `simulate_period` is an event loop implementing Rules A, B and C as written. It records events and the end state when `record=True`. Parameters are loaded once at import.
- Fitted values on `data/` (15 days): μ = 0.33318 per minute (4574 durations, mean about 3.0 min). Arrival rates are in `sim/params.json`.

**Checks run (`tmp/smoke_test.py`, made-up inputs only):**
- Rule B 1 takes a Standard customer who has waited exactly 5.0 minutes, ahead of a waiting Premium.
- Rule B 2 takes the latest-arriving Premium when the Standard has waited 4.5 minutes.
- Rule B 3 takes the earliest Standard when no Premium is waiting.
- At the same instant, the departure is processed before the arrivals, and the Premium arrival is numbered before the Standard.
- Splitting one run into two windows (`t_stop=7`, then `t_start=7`) gives the same service starts as the whole run.

**Choices I made where the description was silent (please redirect if wrong):**
- Customer ids for arrivals: if both arrival lists are fixed, the id is the position in the whole-period merged list. Otherwise it is the position among arrivals from `t_start` on.
- Simulated arrivals are generated only up to `min(t_stop, 30)`, since the rate is defined per 30-minute period.
- Rule B ties: among Standard customers with equal arrival times, the earliest in queue order is taken; among Premium customers, the latest in queue order.
- Remaining service for in-service customers with unknown totals is drawn at the start of the call, in agent order.
- The number of days is the count of distinct `day` values in `history.jsonl`.

**Not checked:** the debug test "6" uses a state with a queued customer and idle agents, which the system cannot reach. Its output is not meaningful, so I did not rely on it. I did not compare the fitted service distribution with the data beyond the MLE itself.

READY FOR REVIEW. Summary: first build of the call-centre simulator (`sim/fit.py`, `sim/simulator.py`, `sim/params.json`), implementing the System description as read from `CLAUDE.md` on disk. It has been smoke-tested on made-up inputs only.