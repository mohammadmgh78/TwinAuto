# Review of round 1

## Problems found

### 1. Server 2 overflow threshold is 3 waiting, not 5

**What the simulator does.** `sim/simulator.py` (`OVERFLOW_THRESHOLD = 5`) starts a customer at Server 2 only when at least 5 customers are waiting (queue length counting the customer about to start). The description (`description/round1.md`, *Server 2 (overflow)*) and `documents/user_prompt.md` say the same.

**What the real system does.** Server 2 starts as soon as **3** customers are waiting (counting the front customer that it takes). Evidence from `data/events.csv`, replayed in the recorded order with the queue state carried across periods:

- Server 2 starts with a queue of exactly 3 waiting: 739 times; 4: 153; 5: 98; 6: 81. It never starts with 0, 1 or 2 waiting.
- Server 2 is idle after an instant with 3 or more waiting: 0 times. It is idle after an instant with 2 waiting: 1115 times. So the rule is "3", not "2" or "4".
- Every Server 2 start in the real log happened while Server 1 was busy, as it must, since Server 1 takes the queue first.

**Effect on the simulator, using the recorded inputs.** I replayed all 240 periods (15 days x 16) through the submitted `simulate_period`, with the recorded arrivals, service requirements and start-of-period states, and compared with `events.csv`:

- Event sequences differ in **164 of 240** periods.
- Server 2 starts: 691 in the submitted model's log (`model_log/round1.csv`), 1071 in the real log.
- Balks: 188 simulated, 114 real.
- Mean `y2` over the 240 periods: 0.153 simulated, 0.231 real.
- Mean `y1` over periods with departures: 3.67 simulated, 2.92 real.
- First divergence: day 1, period 3. At t = 3.419411 customer 4 arrives. The queue is then customers 2, 3, 4 (three waiting) and Server 1 is busy with customer 1 until 3.851585. The real system starts customer 2 on Server 2 at 3.419411 (`events.csv`). The simulator leaves Server 2 idle, and customer 2 waits for Server 1 at 3.851585.

**What the rule should be.** When Server 2 is idle and at least **3** customers are waiting in the queue (counting the front customer), Server 2 immediately starts the front customer. This check is made when Server 2 becomes free and whenever a customer joins the queue, and at most one start per check, as now. Changing this one constant to 3 is enough: a diagnostic copy of the submitted simulator with only `OVERFLOW_THRESHOLD = 3` reproduces all 240 periods exactly (every event, `y1`, `y2`, `n_balk`).

The decision maker's note says to follow the data where they contradict the documents and to record that in `conversation.md`. That is for the collector to do; I have not written to `conversation.md`.

## What I checked

- **Capacity and balking.** The real system never has more than 8 in the system. No customer joins when 8 are in the system, and every balk occurs with exactly 8. The simulator matches both rules.
- **Server 1 rule.** Server 1 is never idle with a non-empty queue after an instant, and the FCFS front customer is the one started. The simulator matches this.
- **Event order at one instant.** Departures are processed first, Server 1 before Server 2. Arrivals follow in order, with the Server 1 rule and then the Server 2 rule. My reading of the real log is consistent with this order, and the simulator reproduces it in all periods once the threshold is 3.
- **Service durations.** For every started service, the real departure time minus start time equals the recorded service requirement, to within 1e-4. Service requirements are therefore fixed at start, as the description says.
- **Service distribution.** Lognormal. `fit.py` gives mu = 0.3055 and sigma = 0.5523 from the 4471 history service requirements, which is the same as the MLE on the log scale. The KS test against this lognormal gives p = 0.27 pooled, 0.37 for Server 1 and 0.82 for Server 2. Server 1 and Server 2 durations do not differ (two-sample KS p = 0.47). Service does not vary by period (Kruskal-Wallis p = 0.54). The description's "same distribution for both servers, not varying by period" is supported.
- **Arrival model.** Per-period arrival rates from `fit.py` are sensible (0.26 to 1.14 per minute). The day-to-day dispersion index (variance over mean of counts per period) is between 0.4 and 1.5 for all periods, consistent with Poisson arrivals at a constant rate within each period. Arrivals within a period look roughly uniform in 5-minute bins. Arrivals include balkers, as the description says.
- **Carry-over of state.** The history `state` records the queue and both servers at each period start, including each customer in service with its total requirement. The simulator takes these and the carried-over customers' ids and times as the description says.
- **Outputs.** `y1`, `y2` and `n_balk` are computed over the window as defined. The simulator's `y2` integrates Server 2 busy time over `[t_start, t_stop)` correctly for customers already in service.
- **Interface.** Split-window runs (0–15 then 15–30 minutes, using the state returned at 15) reproduce the whole-period event sequence and balk count in all 240 periods (diagnostic copy with threshold 3).
- **`fit.py` and `params.json`.** Running `fit()` on `data/` reproduces `params.json` exactly.
- **Builder's log.** `model_log/round1.csv` agrees with the submitted code: my run of the submitted code gives the same balk count (188) and Server 2 start count, so the log is not stale.
- **Not checkable from the data.** The remaining-service draw for a customer in service at `t_start` with unknown total, `_draw_conditional_total`, is not exercised by the recorded data, because every state in the history gives the total. I checked it by reading the code: it draws `U` uniform on `[F(e), 1)` and returns `F^-1(U)`, which matches the description. I have not verified it against data.

Scratch scripts and copies are in `tmp/` (`replay2.py`, `threshold.py`, `compare_sim.py`, `split_test.py`, `summary.py`, and the diagnostic copy `tmp/sim_thr3/`). Nothing was changed in `documents/`, `description/`, `data/`, `submission/` or `model_log/`.

VERDICT: PROBLEMS FOUND
