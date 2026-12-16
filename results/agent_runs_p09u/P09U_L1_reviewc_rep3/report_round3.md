# Round 3 review

Scope: `model/sim/` (simulator.py, fit.py, params.json, round-3 code), `model_results/round3/` (10 runs x 15 days), compared with `data/` and `documents/`. Earlier reports: `reports/round1.md`, `reports/round2.md`.

## Problems found

### 1. The model is less congested than the real help desk (waits and queues too small), cause not established

- **What the model does.** Waits are now correct (see "What I checked"). But the round-3 model's congestion is still below the real system's.
- **Evidence.**
  - Periods with mean wait `y1` >= 2 min: 352 of 2400 model period-rows (14.7%). In the data, 64 of 240 periods (26.7%).
  - Periods with time-average queue `y4` >= 2: 116 of 2400 model period-rows (4.8%). In the data, 45 of 240 periods (18.8%). This has been flat across rounds 2 and 3 (4.8%), and round 1 was 7.5%.
  - The gap is in the tail, and both `y1` and `y4` show it. Since the wait logic is now right, the remaining difference is in the system dynamics or the inputs, not the wait bookkeeping.
- **What I ruled out.**
  - *Agent 3's window.* The data bound the window between 8.5 and 18.5 min (see Problem 2). A window of 10 min is already at the low end of that range, so shortening it would move the model further from the data only if the true window is near 8.5 min. It cannot by itself explain a model that is less congested than reality.
  - *Service mean.* Round 2 checked 57 real durations (mean 3.37 min) against the model's 3.31 min. Not the cause unless the sample is unrepresentative.
- **Candidates I could not settle from reading.**
  - *Arrival burstiness.* The real arrivals cluster (e.g. seven calls between 91.64 and 92.37 min on day 2). The model's Poisson arrivals cannot produce that clustering. A Poisson process with the same mean gives the same average load, but clustering produces longer tail queues, which matches the gap.
  - *Rule 4 not covering arrivals to a non-empty queue.* Round 3 lets Agent 3 take a call only when the queue was empty at the arrival. The data may show Agent 3 taking calls when 1-3 are waiting; I did not find a test in the data I read.
- **What would settle it.** (a) Compare the dispersion of real arrival counts per 30-minute period with a Poisson model with the same mean (variance vs mean). If real variance is much larger, the arrival model needs to change (the documents say Poisson). (b) Find a real arrival that waits while Agent 3 has been on the phones within 10 minutes and the queue is 1-3, to test rule 4's scope. (c) Re-run after those and compare the `y1` and `y4` tails again.

### 2. The Agent 3 "on the phones for 10 minutes" rule and its scope are not in the documents I have

- **What the model does.** `simulator.py:147-152` (`on_phones3`): Agent 3 counts as on the phones for 10 minutes after its last completion. `dispatch()` (rule 4, lines 167-171) starts Agent 3 on an arriving call when the queue was empty and Agents 1 and 2 are busy, and the 10-minute window is open. The code cites "System description, Agent roles", which is not in `documents/`. `user_prompt.md` (the only document describing Agent 3) says Agent 3 goes back to the back office at once when nobody is waiting.
- **What the data show.**
  - Agent 3 took arriving calls at once when Agent 1 and 2 were busy and the queue was empty, at gaps of 0.56, 4.7, 6.9 and 8.5 min since its last completion (callers 110, 107, 120, 124 on day 2). Round 3 reproduces these.
  - Agent 3 did not take callers 78 and 79 (arriving 148.60 and 148.75 on day 2), which waited with Agents 1 and 2 busy, 18.5 and 20.6 min after its last completion. Round 3 also does not take them.
  - So the data bound the window between 8.5 and 18.5 min. A value of 10 is consistent, but I cannot confirm it, and I cannot find where "10 minutes" comes from.
- **Rule 4's scope.** The window is used only for arrivals to an empty queue in round 3. Round 2 used it for queued callers too, which the documents do not allow. Round 3's scope is safer, but it is not written down anywhere I can read. The collector must state it, with its source, and must state what happens when 1-3 are waiting and Agent 3 was on the phones recently.
- **What the rule should be.** Write the window and its scope into the description with its source, and confirm its value from the data (it lies between 8.5 and 18.5 min). Until then, the description should state the rule that the data support: an arriving call finds Agents 1 and 2 busy and nobody waiting, and Agent 3 has finished a call within the window, so Agent 3 takes it.

### 3. Driver state across periods cannot be checked

- `simulator.py` reads `state['today']['servers'][2]['last_completion']` to start each period's Agent 3 window, but `out_state()` does not write it, and the driver that builds the state is not in `model/sim/`. So I cannot confirm that Agent 3's last completion carries from one 30-minute period to the next. If it does not, rule 4 and the window are only active inside a period. This is a note, not a confirmed error. The collector or builder should show the driver code, or make `out_state()` return the value.

## What I checked

- **Wait bug (round 1 and round 2 problem).** Fixed in round 3: `start()` now computes `wait = t - c['arr']` (`simulator.py:138`), and the queue-join reset is gone. Checked against the event log: caller 240 (run 1, day 1) calls at 392.36 and starts at 394.41, a wait of 2.05 min, which the model records. Caller 242 calls at 394.74 and starts at 399.09, a wait of 4.35 min, which the model records. Both match the real event timings.
- **Output file.** `model_results/round3/outputs.csv` has 2400 rows (10 runs x 15 days x 16 periods).
- **Arrivals.** 39,701 arrivals in 150 simulated days (about 265 per day), against 3945 / 15 = 263 per real day. Rate (0.5479/min) and Poisson family match `params.json` (3945 arrivals in 7200 min).
- **Service family and mean.** Lognormal, one distribution for all agents (`draw_service`), with the parameters in `params.json`. The mean check in round 2 (3.37 min real vs 3.31 min model) still holds.
- **Dispatch order.** Agents 1 and 2 are checked first, then Agent 3 at 4 or more waiting (rule 3), then rule 4. This matches the documents for rules 1-3.
- **Agent 3 queue trigger.** In the data, caller 96 starts on Agent 3 when the 4th caller arrives, and caller 45 (day 2, 91.90) does the same. The round-3 code implements that trigger (rule 3, line 164); I did not trace these two cases through the round-3 events.
- **Agent 3 chaining.** An Agent 3 completion with a queue starts the next caller at once (`simulator.py:186-188`), as in the data.
- **Queue-length output.** `y4` is the true time-integral of the queue (`advance()`), which is correct.
- **Not checked.** The full distribution of `y2` and `y3` against the data; `service_sigma`; the source of the 10-minute value; the state driver (Problem 3); the data's arrival dispersion (Problem 1).

VERDICT: PROBLEMS FOUND
