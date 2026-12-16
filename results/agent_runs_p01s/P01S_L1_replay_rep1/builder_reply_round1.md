The model is built in `sim/` and passes my debugging checks. The fitted parameters are in `sim/params.json`. I did not validate the model against the history, as the rules require.

**Files read since the start of the session**
- `CLAUDE.md` (re-read from disk at the start of this build). It matches the System description in context, so there is nothing to change. Line 45 is "at least 5 customers are waiting", line 55 is "is 8", and line 74 is the rate fit.
- `data/history.jsonl`, through `sim/fit.py` for the parameter fit and through `tmp/input_check.py` for the input check. I read only the `day`, `period`, `arrivals` and `service` fields.
- I did not open `data/events.csv`, and I did not read any existing code in `sim/` or `tmp/`. `sim/` was empty.

**What I built**
- `sim/fit.py`: `fit(data_dir)` computes λ_p = (arrivals in period p, balkers included) / (30 × 15 days) for p = 0..15. It also fits the lognormal by MLE, with μ = mean(ln T) and σ with divisor n, pooled over all servers and periods. Running it as a script writes `sim/params.json`.
- `sim/simulator.py`: `simulate_period(...)` implements the System description:
  - The 8-in-system balk rule and the Server 1 rule (start if idle and anyone is waiting).
  - The Server 2 overflow rule (start only if at least 5 are waiting).
  - Start checks after each departure and each admitted join, Server 1 before Server 2.
  - Same-instant ordering: departures before arrivals, and arrivals in list order.
  - Starting state, the conditional remaining-service draw, and the fixed service list.
  - Outputs `y1`, `y2`, `n_balk`, and the recorded events and end state.
- Parameters: λ = [0.264, 0.402, 0.587, 0.853, 1.091, 0.913, 0.447, 0.358, 0.404, 0.609, 0.918, 1.142, 0.944, 0.553, 0.433, 0.271] per minute. μ = 0.3055, σ = 0.5523, from 4,471 service times.

**What changed:** nothing, because `sim/` was empty. This is the first build.

**Debug checks** (`tmp/debug_sim.py`, made-up states only, all passing): the Server 1 and Server 2 thresholds, the balk at 8 and its effect on later arrivals, a departure freeing a server and triggering the overflow start, a customer still in service at `t_stop`, the remaining-service draw, and the 8-in-system cap over random periods.

**Input checks** (`tmp/input_check.py`, inputs only):
- Service: a KS test of ln(T) against N(μ, σ) gives D = 0.015, p = 0.27. The lognormal fits the recorded service times adequately.
- Arrivals: per-period count variance is not Poisson-like in several periods. Period 6 has mean 13.4 and variance 5.4; period 15 has mean 8.1 and variance 3.6; period 3 has mean 25.6 and variance 37.4. With 15 days this may be sampling noise, but the validation team should look at it. I kept the Poisson model as specified.

**Choices I made where the description was silent**
- A given `total` smaller than `elapsed` departs at `t_start` (clamped to zero remaining service).
- The pre-start start checks run only when `t_start < t_stop`, since an empty window processes no events.
- `y2` is NaN for a zero-length window.
- Fixed arrival lists are sorted stably by time before processing.
- Simulated arrivals are drawn before service times, so the random draws happen in a fixed order.

READY FOR REVIEW