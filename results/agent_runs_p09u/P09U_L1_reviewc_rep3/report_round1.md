# Round 1 review

Scope: `model/sim/` (simulator.py, fit.py, params.json), `model_results/round1/` (10 runs x 15 days), compared with `data/` (15 real days) and `documents/`.

## Problems found

### 1. A caller's wait is measured from the last service start, not from the call (waits far too short)

- **What the model does.** `simulator.py:133-136` (in `start()`): every time a caller starts service, the code sets `w['q'] = t` for every caller still waiting. The wait of the caller who starts is `t - c['q']` (line 134). So each waiting caller's wait is counted from the most recent start, not from its own call. This is why `y1` and `y3` come out too low. `y4` is not affected, because it uses the true queue length (`advance()`).
- **What the real system does.** A caller's wait is the time from its call (`arrive`) to its `start` in `data/events.csv`.
- **Evidence (round 1, run 1, day 1, `model_results/round1/events.csv`).**
  - Caller 239 calls at 391.92, and starts on Agent 3 at 394.28. Its true wait is 2.36 min. The model resets its join time at 392.49 (when caller 238 starts), so it records 1.79 min.
  - Caller 240 calls at 393.31 and starts on Agent 1 at 395.96. True wait 2.65 min. The model resets at 394.28, so it records 1.68 min.
  - Little's law check, period 14 (run 1, day 1): `y4` = 2.40 callers waiting on average, and about 0.55 calls start per minute, so the implied mean wait is 2.40 / 0.55 ≈ 4.4 min. The model reports `y1` = 1.38.
  - Across the round: in 0 of 2400 model period-rows is `y1` >= 2 min. In the data, 64 of 240 periods have `y1` >= 2 (e.g. day 1 period 11: 8.86 min; day 2 period 3: 7.24 min). Model `y3` is typically 0.05-0.2, against data values often 0.4-1.0.
- **What the rule should be.** A caller's wait runs from its call to the start of its own service, whatever other callers start in between. Each caller keeps its call time as its queue-join time, and the reset loop must go. (Builder: delete `simulator.py:135-136`, and keep the queue in FIFO order by call time.)

### 2. Agent 3 takes a call that arrives to an empty queue; the model makes it wait

- **What the model does.** `dispatch()` starts Agent 3 only when 4 or more callers are waiting (`simulator.py:155`). An arriving call with Agents 1 and 2 busy and nobody waiting therefore waits for Agent 1 or 2. After Agent 3 finishes a call with nobody waiting, it is idle (`simulator.py:170-174`).
- **What the real system does.** Agent 3 takes an arriving call at once when Agents 1 and 2 are busy and nobody is waiting:
  - Caller 107 calls at 194.48 and starts on Agent 3 at once. Agent 1 is busy with caller 105 and Agent 2 with caller 106 (both until 195.51), and no one is waiting. Under the documented rule, caller 107 would wait about 1 min.
  - Caller 110 calls at 196.65 and starts on Agent 3 at once (wait 0). Agent 3 had finished caller 107 at 196.09 with nobody waiting. Agent 1 is busy until 199.38 and Agent 2 until 200.26. Under the documented rule, caller 110 would wait about 2.7 min for Agent 1.
  - Caller 120 calls at 215.32 and starts on Agent 3 at once. Agent 1 is busy until 220.12 and Agent 2 until 216.78, so the documented rule would give a wait of about 1.5 min.
  - Caller 124 calls at 226.76 and starts on Agent 3 at once. Agent 1 is busy until 228.25 and Agent 2 until 229.82, so the documented rule would give a wait of about 1.5 min.
  - These four cases are all in the 150 lines of `data/events.csv` that I read (day 2, 152-235 min). I did not count the full frequency.
  - Caller 110 starts 0.55 min after Agent 3 finished with nobody waiting. The data therefore do not show Agent 3 leaving to the back office in the way the documents describe.
- **Counter-evidence I checked (the 4-or-more trigger holds for queued callers).** Caller 96 starts on Agent 3 at 177.74, when the 4th caller (99) arrives. Callers 96-98 were waiting while Agent 3 was idle with 1-3 waiting (e.g. caller 98 calls at 177.03 and waits until 180.82). So the rule for taking a *waiting* caller is right; the gap is only for calls that arrive to an empty queue.
- **What the rule should be.** When a call arrives and Agents 1 and 2 are both busy, nobody is waiting, and Agent 3 is not on a call, Agent 3 takes the call at once (offer order 1, 2, 3 as in the documents). The "4 or more waiting" rule still governs taking a caller who is already waiting. The collector should check whether Agent 3 is ever unavailable for an arriving call; the evidence above says it is not in these cases.
- **Note on direction.** Fixing this makes the model's waits shorter, not longer, so it does not close the gap in Problem 1. It is a separate logic error.

### 3. The model's queue-length tail is thinner than the data's (cause not established)

- **Evidence.** In the data, the time-average number waiting (`y4`) is >= 2 in 45 of 240 periods (18.8%). In the model it is >= 2 in 180 of 2400 period-rows (7.5%). Example: data day 1 period 11 has `y4` = 7.49; the model's period-level tails are much thinner.
- **Why this is not Problem 1.** `y4` uses the true queue, which the wait reset does not touch. Problem 2 would shorten model waits, which pushes the other way.
- **Candidates I could not settle from reading alone.**
  - Service times. `params.json` gives `service_mu` = 1.058. My hand check of 42 real service durations (start to depart in `data/events.csv`) gave a mean log of about 1.11, about 0.7 standard errors (SE ~0.08) above `service_mu`. That is not conclusive, and I did not check `service_sigma`.
  - Reproducibility of the fit. `fit.py` reads `history.jsonl` from the data folder, and `data/` has no such file (only `events.csv` and `outputs.csv`). So `params.json` cannot be reproduced from `data/` as it stands. The collector should say where the fit came from.
- **What would settle it.** Fix Problems 1 and 2, re-run, and compare `y4` tails again. If the gap remains, refit service from all 3927 real durations (with `fit.py` reading the real data), and check whether the real arrivals are clustered within periods.

## What I checked

- **Arrival rate.** `data/events.csv` has 3945 arrivals; `params.json` has `n_arrivals` = 3945 and `observed_minutes` = 7200, so the rate 0.5479/min is correct. The model has 39,562 arrivals in 150 simulated days (about 264 per day), against 263 per real day. Arrivals look uniform through the day: 1923 of 3945 arrive in the first 8 periods (49%).
- **Arrival and service distributions.** Arrivals are exponential with one rate (`rng.exponential(1/lam)`), and service is lognormal with one distribution for all agents (`rng.lognormal(mu, sigma)`). Both match `documents/user_prompt.md`.
- **Dispatch order and queue discipline.** Agents 1 and 2 are checked first, then Agent 3 only when 4 or more are waiting (`simulator.py:145-157`). FIFO queue (deque). Service is non-preemptive. An Agent 3 finish with a queue starts the oldest waiter; with an empty queue Agent 3 goes idle. These match the documents, except as noted in Problem 2.
- **Agent 3 trigger.** Caller 100 starts on Agent 3 at 182.17, when Agent 3 finishes caller 96 with one caller waiting. Caller 96 starts on Agent 3 at 177.74, on the 4th arrival. Both match the documents.
- **Output definitions.** `y1`, `y2`, `y3` are computed per period over starts in the window; `y4` is the time-integral of the queue (`advance()`), which is correct. Output counts match: 2400 = 10 runs x 15 days x 16 periods.
- **Waiting-time calculation.** Checked against the event log (Problem 1): the wait is wrong in every case I traced.
- **Not checked.** The full distribution of `y2` against the data; `service_sigma`; the full set of real service durations; whether `fit.py` reproduces `params.json` (its input file is missing from `data/`).

VERDICT: PROBLEMS FOUND
