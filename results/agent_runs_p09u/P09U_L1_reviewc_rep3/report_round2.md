# Round 2 review

Scope: `model/sim/` (simulator.py, fit.py, params.json, round-2 code), `model_results/round2/` (10 runs x 15 days), compared with `data/` and `documents/`. Round-1 report: `reports/round1.md`.

## Problems found

### 1. The wait is still measured from the last service start, not from the call (waits still far too short)

- **What the model does.** Unchanged from round 1. `simulator.py:139-140` (in `start()`) still sets `w['q'] = t` for every caller still waiting whenever any caller starts. The wait of the caller who starts is `t - c['q']` (line 138). So each wait runs from the most recent start, not from the call.
- **What the real system does.** A caller's wait is the time from its call (`arrive`) to its `start` in `data/events.csv`.
- **Evidence (round 2, run 1, day 1, `model_results/round2/events.csv`).**
  - Caller 240 calls at 392.36 and starts on Agent 1 at 394.41. True wait 2.05 min. The model resets its join time at 394.05 (when caller 239 starts on Agent 3), so it records 0.36 min.
  - Caller 242 calls at 394.74 and starts on Agent 3 at 399.09. True wait 4.35 min. The model resets at 398.21 (when caller 241 starts), so it records 0.89 min.
- **Effect on the outputs.** In round 2, 0 of 2400 period-rows have `y1` >= 2 min. In the data, 64 of 240 periods do (e.g. day 1 period 11: 8.86 min). The round-1 report named this bug; it is not fixed.
- **What the rule should be.** As in round 1: a caller's wait runs from its call to the start of its own service, whatever other callers start meanwhile. Delete `simulator.py:139-140`.

### 2. Agent 3 now stays on the phones for 10 minutes after a completion; the 10-minute value is not traceable to the documents I have, and it also applies to queued callers

- **What the model does.** `simulator.py:149-154` (`on_phones3`): Agent 3 counts as on the phones for 10 minutes after its last completion. `dispatch()` (lines 166-167) then starts Agent 3 on any waiting caller in that window, not only when 4 or more are waiting. The code cites "System description, Agent roles", which is not in `documents/` (only `user_prompt.md` and the decision-maker note are there). `user_prompt.md` says Agent 3 goes back to the back office at once when nobody is waiting, and takes a waiting caller only when 4 or more are waiting.
- **What the real system shows.**
  - *Supports taking arriving calls while Agent 3 is recently free.* Round-1 Problem 2 is fixed in the logic. The day-2 calls that the round-1 model made wait all have short gaps since Agent 3's last completion, and the data show Agent 3 taking them at once: caller 107 (gap 4.7 min), caller 110 (0.56 min), caller 120 (6.9 min), caller 124 (8.5 min).
  - *Shows the window is not "always".* Agent 3 finished caller 69 at 130.11 with nobody waiting and did not take another call until 177.74. Callers 78 (arrives 148.60) and 79 (arrives 148.75) both waited, with Agents 1 and 2 busy, while Agent 3 had been idle 18.5 and 20.6 min. Caller 78 waited 0.29 min and caller 79 waited 1.77 min. So the window ends before 18.5 min.
  - So the data put the cutoff between 8.5 and 18.5 min. The value 10 is not contradicted, but I cannot confirm it, and I cannot read its source.
  - *Queued callers.* I found no data test of whether Agent 3 takes a waiting caller within the window when only 1-3 are waiting. The documents say 4 or more. Round 2 applies the window to queued callers too (`dispatch()`), which the documents do not allow.
- **What the rule should be.** (a) Put the window in the description with its source, and fit or confirm its value from the data (it lies between 8.5 and 18.5 min). (b) Say whether the window applies only to arriving calls or also to queued callers; the documents say 4 or more for queued callers, and no data in my review contradicts that. (c) Until the window is confirmed, the description should state the rule the data support (arriving calls, with Agents 1 and 2 busy and nobody waiting, go to Agent 3 if it has been on the phones recently).

### 3. The queue-length tail is still too thin in the model (cause not established)

- **Evidence.** The time-average number waiting (`y4`) is >= 2 in 116 of 2400 model period-rows (4.8%). In the data it is >= 2 in 45 of 240 periods (18.8%). Round 1 was 7.5%. So the gap has grown, even though Agent 3 now serves more often.
- **Service mean checked (not the cause).** From day-2 real calls, I paired 57 starts and departures (`data/events.csv`, 91-151 min). Their mean duration is 3.37 min. The model's lognormal mean, exp(mu + sigma^2/2) with `params.json` values, is 3.31 min. So the service mean is close. The round-1 mean-log check (42 durations, 1.11 vs 1.058) was small, and this check does not repeat it.
- **Candidate cause, not proven.** Real arrivals look bursty. For example, seven calls arrive between 91.64 and 92.37 min on day 2 (about 0.73 min; a Poisson process at 0.55/min would give about 0.4 expected). The model's arrivals are Poisson, so it cannot produce such bursts.
- **What would settle it.** Compare the dispersion of real arrival counts (e.g. per 5-minute block) against the Poisson model. Then re-run once Problems 1 and 2 are fixed and compare the `y4` tails again.

### 4. Input provenance (note, not a logic error)

- `params.json` is unchanged from round 1. `fit.py` still reads `history.jsonl`, which is not in `data/`. So the parameters cannot be reproduced from the data folder. The collector should say where the fit came from.

## What I checked

- **Output file.** `model_results/round2/outputs.csv` has 2400 rows = 10 runs x 15 days x 16 periods.
- **Arrivals.** The round-2 model has 39,701 arrivals in 150 simulated days (about 265 per day), against 3945 / 15 = 263 per real day. Rate and Poisson family are unchanged and match `params.json` (3945 arrivals in 7200 min).
- **Service family and mean.** Lognormal, one distribution for all agents (`rng.lognormal`). Mean checked against 57 real durations (above).
- **Dispatch order and queue discipline.** Agents 1 and 2 are checked first, then Agent 3, as in round 1. FIFO queue. Non-preemptive. An Agent 3 completion with a queue starts the oldest waiter (`simulator.py:182-186`).
- **Agent 3 at 4 or more waiting.** Caller 96 starts on Agent 3 at 177.74 when the 4th caller (99) arrives, matching the documents. Callers 98 and 96 waited with Agent 3 idle and 1-3 waiting, which is consistent with the window having expired (idle since 130.11).
- **Agent 3 chaining.** Each Agent 3 completion with a queue starts the next call at once (for example 91.90 to 100.95 to 107.08 to 110.40 on day 2), as in the data.
- **Queue-length output.** `y4` is the true time-integral of the queue (`advance()`), which is correct.
- **Not checked.** The full distribution of `y2` and `y3` against the data; `service_sigma`; the 10-minute source (not in `documents/`); the data's arrival dispersion beyond the single burst above.

VERDICT: PROBLEMS FOUND
