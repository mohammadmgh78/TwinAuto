The model is built in `sim/`, and it is ready for review. I did not validate it against the history.

**Files read since my last message:** `builder/CLAUDE.md` (read from disk, matches the copy in the session context), and the folder listing. `data/history.jsonl` was read only by `sim/fit.py` and by a KS check on the recorded service times. I did not open `data/events.csv`. `sim/` did not exist before, so there was no existing code to compare against.

**What I built**
- `sim/fit.py`: `fit(data_dir)` returns the arrival rate per (type, period) as count ÷ (days × 30 min), and μ as count ÷ sum of service times. Running `python sim/fit.py data` writes `sim/params.json`. The fitted μ is 0.3332/min (mean service 3.00 min), from 4574 service requirements. Each period has 15 days.
- `sim/simulator.py`: `simulate_period(...)` with the interface as specified. It covers the event ordering, the arrival rule, the completion rule (5-minute test, then latest Premium, then S*), fixed and simulated arrivals and service, state carry-over, and `record=True` output.

**Rule comparison:** There was no prior `sim/`, so I implemented every rule from the current System description. The rules I checked against the code are the completion rule (lines 58–61), the event order (line 45), and the Poisson and exponential input models (lines 75–85).

**Debug checks (made-up inputs, `tmp/debug_sim.py`):**
- In a hand-built case, the Standard customer who had waited 7.5 min is taken first at t=10. At t=4, a Standard customer who had waited 4 min does not beat the waiting Premium. The event order and ids match the rules.
- Simulated runs complete with events in time order.
- Running a window in two halves with the state carried over works.

**Input check:** The fitted exponential service family fits poorly. The KS test gives D = 0.29 with p ≈ 0. The recorded service times are less dispersed than exponential (10th/50th/90th percentiles 1.48 / 2.68 / 4.88, against 0.32 / 2.08 / 6.91 for the fitted exponential). As the rules require, I kept the exponential and am reporting it here, not replacing it.

**Choices I made where the description is silent:**
- If only one arrival type is fixed, all arrivals from `t_start` on are numbered in time order from 0. Ids come from the full-period positions only when both lists are given.
- An arrival-gap rate is looked up from `period + floor(t/30)`. If that goes past period 15, the code raises an error.
- A rate of 0 means no arrivals of that type.
- A zero-length service that ends at the same instant is handled before the arrivals at that instant.
- For a state customer with `total` None, the reported `total` is elapsed plus the fresh draw.

READY FOR REVIEW