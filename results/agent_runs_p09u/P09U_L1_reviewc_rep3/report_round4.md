# Round 4 review

Scope: `model/sim/` (simulator.py, fit.py, params.json, round-4 code), `model_results/round4/` (10 runs x 15 days), compared with `data/` and `documents/`. Earlier reports: `reports/round1.md` to `reports/round3.md`.

## Problems found

### 1. The model is still less congested than the real help desk (waits and queues too small), cause not established

- **What the model does.** Waits are correct (the wait runs from the call, as in round 3). The congestion is still below the real system's.
- **Evidence.**
  - Periods with mean wait `y1` >= 2 min: 352 of 2400 model period-rows (14.7%). In the data, 64 of 240 (26.7%).
  - Periods with time-average queue `y4` >= 2: 116 of 2400 (4.8%). In the data, 45 of 240 (18.8%).
  - These counts are the same as in round 3. The round-4 outputs match the round-3 outputs in every row I compared (e.g. run 1, days 1-2, periods 0-20), so this round changes nothing in the results.
- **What I ruled out.**
  - *Wait bookkeeping.* Fixed since round 3, and checked again (see below).
  - *Service mean.* Round 2 checked 57 real durations (mean 3.37 min) against the model's 3.31 min.
  - *Agent 3's window alone.* The data bound the window between 8.5 and 18.5 min; the model's 10 min is near the low end, so the window does not explain a model that is less congested than the data.
- **Candidates not yet tested.**
  - *Arrival burstiness.* Real calls cluster (e.g. seven calls between 91.64 and 92.37 min on day 2). The model's Poisson arrivals cannot produce that, and clustering would lengthen tail queues.
  - *Rule 4's scope.* Rule 4 lets Agent 3 take a call only when the queue was empty at the arrival. The data might show Agent 3 taking calls while 1-3 are waiting; I have not found such a case in the data I read.
- **What would settle it.** (a) Compare the variance and mean of real arrival counts per 30-minute period (all 240 periods) with a Poisson model. If the real variance is much larger, the arrival model needs to change, which the documents' Poisson description would then contradict. (b) Find a real arrival that waits while Agent 3 has been on the phones within 10 minutes and 1-3 are waiting, to test rule 4's scope. (c) Re-run and compare the `y1` and `y4` tails again.

### 2. The Agent 3 "on the phones for 10 minutes" rule has no source in the documents I have

- **What the model does.** `simulator.py:150-155` (`on_phones3`): Agent 3 counts as on the phones for 10 minutes after its last completion. Rule 4 (lines 170-174) then starts Agent 3 on an arriving call when the queue was empty and Agents 1 and 2 are busy. The docstring cites "System description, Agent roles", which is not in `documents/`. `user_prompt.md` says Agent 3 goes back to the back office at once when nobody is waiting, so the 10-minute rule is not in the one description I have.
- **What the data show.** Agent 3 took arriving calls at once with Agents 1 and 2 busy and the queue empty, at gaps of 0.56, 4.7, 6.9 and 8.5 min since its last completion (callers 110, 107, 120, 124 on day 2). Agent 3 did not take callers 78 and 79 (arriving 148.60 and 148.75 on day 2), which waited 18.5 and 20.6 min after its last completion. So the cutoff lies between 8.5 and 18.5 min. The value 10 is consistent with the data; I cannot confirm it, and I cannot find where it comes from.
- **What the rule should be.** Write the window, its value and its scope (arrivals to an empty queue only, as in rule 4) into the description with their source. Confirm the value from the data, which bound it between 8.5 and 18.5 min.

### 3. The window now depends on a field that the model does not produce, and its clock is unchecked

- **What the model does.** Round 4 reads Agent 3's last completion from `state['today']['completions']` (`simulator.py:61-65`, last server-3 entry). `out_state()` (lines 218-232) does not write `completions`, and the driver that builds the state is not in `model/sim/`. The comment says the times are "relative to period start".
- **Why it matters.** If the driver carries completions from earlier periods without converting them to the current period's clock, the window is wrong across period boundaries. If the driver does not supply the field at all, rule 4 never fires across periods. I cannot tell which from the files I have. The results (which show Agent 3 taking calls after completions in an earlier period) cannot distinguish these cases either, since I did not trace a cross-period case.
- **What would settle it.** The builder or collector should provide the driver code, or show that `completions` is stored on the same clock as the period. A cross-period trace (an Agent 3 completion just before a period boundary, then an arrival to an empty queue just after it) would confirm it.

## What I checked

- **Wait calculation.** `start()` uses `wait = t - c['arr']` (line 141). The queue-join reset is gone. Checked in the round-3 events (run 1, day 1); I did not trace the round-4 events. Caller 240 calls at 392.36 and starts at 394.41 (wait 2.05 min); caller 242 calls at 394.74 and starts at 399.09 (wait 4.35 min). The round-4 outputs match round 3 in the rows I compared, so the same timings are expected, but that is not a trace of round 4.
- **Output file.** 2400 rows (10 runs x 15 days x 16 periods).
- **Arrivals.** 39,701 arrivals in 150 simulated days (about 265 per day), against 3945 / 15 = 263 per real day. Rate (0.5479/min) and Poisson family match `params.json` (3945 arrivals in 7200 min).
- **Service family and mean.** Lognormal, one distribution for all agents (`draw_service`), with the parameters in `params.json`. The round-2 mean check (3.37 min real vs 3.31 min model) still holds.
- **Dispatch order.** Agents 1 and 2 first, then Agent 3 at 4 or more waiting (rule 3, lines 167-169), then rule 4. This matches the documents for rules 1-3. Callers are served first come, first served.
- **Agent 3 queue trigger.** In the data, caller 96 starts on Agent 3 when the 4th caller arrives, and caller 45 (day 2, 91.90) does the same. The code implements that trigger; I did not trace those two cases through round-4 events.
- **Agent 3 chaining.** An Agent 3 completion with a queue starts the next call at once (lines 187-191), as in the data.
- **Queue-length output.** `y4` is the true time-integral of the queue (`advance()`), which is correct.
- **Not checked.** The full distribution of `y2` and `y3` against the data; `service_sigma`; the source of the 10-minute value; the driver (Problem 3); arrival dispersion (Problem 1); every row of the round-4 outputs (I compared a sample against round 3).

VERDICT: PROBLEMS FOUND
