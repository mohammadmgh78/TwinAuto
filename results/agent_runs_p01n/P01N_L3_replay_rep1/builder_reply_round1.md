The model is built in `sim/`, and it's ready for review.

**Files read since my last message:** `builder/CLAUDE.md` (re-read from disk), `builder/data/history.jsonl` (first 3 lines to check the format, then the full file via the fit script). I did not open `data/events.csv`. The directory listing showed no existing `sim/` or `tmp/` code.

**CLAUDE.md check:** This is the first build, since `sim/` did not exist. I built from the current System description. The rule text matches the copy I had at session start, including the 6-customer cap, the Server 2 threshold of 5, the departures-first ordering, and the two input families.

**What I built**
- `sim/fit.py`: `fit(data_dir)` estimates the 16 per-period arrival rates (arrivals ÷ (days × 30)) and one exponential service rate (1 ÷ mean requirement). Running it as a script writes `sim/params.json`.
- `sim/params.json`: service rate 0.6343/min (mean 1.577 min, 4,471 customers, 15 days). Arrival rates range from 0.27/min (period 0 and 15) to 1.14/min (period 11).
- `sim/simulator.py`: `simulate_period` is an event loop that follows the System description. Each item below is one thing I implemented:
  - balking at N ≥ 6, and Server 1 / Server 2 dispatch with the queue length re-checked after each start;
  - departures processed before arrivals at the same instant, Server 1 before Server 2;
  - fixed arrivals (ids by position, pre-`t_start` skipped) or simulated Poisson arrivals;
  - fixed service values consumed in order by starts at or after `t_start`, otherwise exponential draws;
  - in-service customers at `t_start`, with the departure time and the drawn remaining service when `total` is `None`;
  - the outputs `y1`, `y2`, `n_balk` over the window, and `events`/`state` when `record=True`.

**Debug checks (in `tmp/debug_run.py`, made-up inputs only):** The run confirmed the following. Balking occurs at 6 in system. Server 2 starts only with ≥5 waiting. An initial in-service customer departs at `t_start + (total − elapsed)`. A window starting at `t_start = 3` processes the events correctly. The ids of simulated arrivals and of the state are correct. The y2 value of 1/6 matches a 5-minute Server 2 service in a 30-minute window.

**Input model checks (`tmp/input_check.py`, only the recorded inputs):**
- **Service:** the exponential fit is poor. KS statistic 0.248 against Exp(0.634), p ≈ 1e-242. I kept the exponential family as specified and am flagging it for the validation team and the collector.
- **Arrivals:** I computed the interarrival sample (4,586 gaps) but did not run a test on it, so I have no result on the arrival fit.

I did not run any validation of the outputs against the history.

READY FOR REVIEW