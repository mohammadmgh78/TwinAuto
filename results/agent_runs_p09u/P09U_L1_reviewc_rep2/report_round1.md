# Review of round 1

## Problems found

### 1. Waiting time is measured from the last service start, not from the call (model `simulator.py`, `_Run.start`, lines 133–136)

- **What the model does:** every time a caller starts service, `start()` sets the queue-join time `q` of every caller still waiting to the current time (`for w in self.queue: w['q'] = t`). The wait of the next caller to start is then computed as `wait = t - c['q']` (line 134), which is the time since the previous start, not the time since that caller called. Waits are therefore understated, and `y1` and `y3` are biased low.
- **What the real system does:** the wait of a call is the time from the call (`arrive`) to the start of service (`start`), as stated in `CLAUDE.md` for `y1`. The real log gives this directly: `wait = start time − arrive time` for the same `id`.
- **Evidence (round 1, run 1, day 1, periods 0–1 = minutes 0–30):** the model's log has these starts (`model_results/round1/events.csv`):
  - caller 3 arrives 3.39, starts 3.85 on agent 2 (wait 0.46). Caller 4 (arrived 3.49) is left waiting, and its `q` is reset to 3.85.
  - caller 4 starts 4.36 on agent 1. True wait = 4.36 − 3.49 = **0.87**. The model's wait = 4.36 − 3.85 = **0.51**.
  - caller 8 arrives 9.75, starts 11.64 (true wait 1.89). Caller 9 (arrived 11.30) is still waiting; its `q` is reset to 11.64.
  - caller 9 starts 11.85. True wait = 11.85 − 11.30 = **0.55**. The model's wait = 11.85 − 11.64 = **0.21**.
  - Caller 12 starts at 16.22 with true wait 1.62; caller 13 (arrived 16.16) is reset to 16.22 and starts at 17.61. True wait 1.45; model wait 1.39.
  - The 17 starts in period 0 of this run have a true mean wait of 10.68 / 17 = **0.628** min. The model's `y1` for that period is **0.5827** (`model_results/round1/outputs.csv`, run 1, day 1, period 0). The gap is exactly the three understated waits above (0.37 + 0.34 + 0.06 = 0.77 min total, 10.68 − 0.77 = 9.91 = 17 × 0.5827). So the reported `y1` is reproduced by the bug and no other cause.
  - `y3` (share waiting more than 2 min) is computed from the same understated waits, so it is also biased low. Any caller who waited more than 2 min after a previous start would be missed.
- **What the rule should be:** the wait of a caller is `t_start − arr`, where `arr` is the time the call arrived. `start()` must not change the queue-join time of callers still waiting. Remove the loop `for w in self.queue: w['q'] = t`, and compute `wait = t - c['arr']` (or keep `q` equal to `arr` for every caller, which is what the state already records). The same applies to the `q` carried in the state between periods: it must stay the arrival time, so that the wait of a caller that spans a period boundary is measured from the call.

## What I checked

- **Documents vs. model logic (`simulator.py`, `fit.py`, `params.json` vs. `documents/user_prompt.md`):**
  - Poisson arrivals with one constant rate (lines 102–109): correct. Arrivals are generated with exponential gaps of mean 1/λ.
  - First-come, first-served queue; no balking or abandonment: correct (`queue` is a FIFO `deque`; `popleft` on start).
  - Non-preemptive lognormal service for all agents, one distribution (`draw_service`, `rng.lognormal(mu, sigma)`): correct.
  - Agents 1 and 2 always on the phones; dispatch in the order 1, 2, 3 at every arrival and every departure (`dispatch`, lines 145–157): correct.
  - Agent 3 joins when 4 or more callers are waiting (`len(self.queue) >= 4`, line 155): correct.
  - After a call ends, Agent 3 takes the longest-waiting caller if one is waiting, and otherwise goes to the back office at once (`depart` branch, lines 170–173): correct.
  - Same-time ordering (departures before arrivals) and the handling of the 30-minute window (`t_start`, `t_stop`) are sensible.
- **Agent 3 share in the logs:** in the real log, 496 of 3944 starts (12.6%) are on server 3. In the model's round-1 log, 5041 of 39431 starts (12.8%) are on server 3. These are close. I did not check the rule in each individual case.
- **Arrival rate:** the real log has 3945 `arrive` events over 15 days, and the 15 days have 480 minutes each (7200 minutes). That gives 3945 / 7200 = 0.54792 calls per minute, which matches `params.json` (`arrival_rate` 0.5479166…). The model's round-1 log has 39562 arrivals over 10 runs × 15 days = 263.7 per day, against 263 per day in the real log. The arrival count is consistent.
- **Number of services:** the real log has 3944 `start` events and `params.json` says `n_service` = 3944, which matches. The model's round-1 log is consistent with a service-time mean of about 3.3 min, as implied by the fitted parameters.
- **Not verified:**
  - `service_mu` and `service_sigma` in `params.json` cannot be checked by reading. `fit.py` reads `data/history.jsonl`, which does not exist in `data/` (the data are in `events.csv`). So `fit.py` as written cannot regenerate `params.json` from the data folder, and I could not confirm where the values came from. This is a point for the builder or collector to explain. It is not a logic error in the simulator.
  - In the real log, 17 callers start service but have no `depart` event on the same day (3944 starts, 3927 departs). In the model's round-1 log, the count is 271 over 150 day-runs (about 1.8 per day against 1.1 per day in the real log). For a load of about 1.8 erlangs, about 1.8 calls would be in service at the close of the day. The real-log count is lower, and the difference is about 1.9 standard deviations for 15 days. This is weak evidence and I cannot establish a cause from reading. It could come from the service-time distribution or from how the day ends in the real log. I did not count it as a problem.
- **Output definitions:** `y4` is the time-average of `len(queue)` (`advance`, `outputs`), which matches the definition in `CLAUDE.md`. `y2` is the share of starts on server 3, and `y3` is the share with wait above 2 min, both correct apart from the wait bug above.

VERDICT: PROBLEMS FOUND
