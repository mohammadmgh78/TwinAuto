# Round 5 review

Scope: `model/sim/` (simulator.py, fit.py, params.json, round-5 code), `model_results/round5/` (10 runs x 15 days), compared with `data/` and `documents/`. Earlier reports: `reports/round1.md` to `reports/round4.md`.

## Problems found

### 1. The model is still less congested than the real help desk, though much closer (cause not established)

- **What the model does.** Round 5 uses 16 arrival rates, one per 30-minute period, fitted from the real arrival counts (`params.json` `arrival_rates`; `simulator.py:244`). This is a change from round 4 and is discussed under "What I checked".
- **Evidence.**
  - Periods with mean wait `y1` >= 2 min: 515 of 2400 model period-rows (21.5%). In the data, 64 of 240 (26.7%). Round 4 was 14.7%.
  - Periods with time-average queue `y4` >= 2: 284 of 2400 (11.8%). In the data, 45 of 240 (18.8%). Round 4 was 4.8%.
  - The gap is smaller but still there in both tails.
- **Candidates not yet tested.**
  - *Arrival burstiness within a period.* Real calls cluster; for example, seven calls arrive between 91.64 and 92.37 min on day 2. The model's arrivals are Poisson within each period, so they cannot produce such clusters. Clustering would lengthen tail queues, which matches the remaining gap.
  - *Rule 4's scope.* Rule 4 lets Agent 3 take a call only when the queue was empty at the arrival. I have not found a real case in the data I read that tests whether Agent 3 takes calls while 1-3 are waiting.
- **What would settle it.** (a) Compare the variance of real arrival counts per 5-minute block with a Poisson model with the same rate in each block (variance vs mean). If the real variance is much larger, the arrival model needs a clustered process, which the documents do not describe. (b) Find a real arrival that waits while Agent 3 has been on the phones within 10 minutes and 1-3 are waiting, to test rule 4's scope. (c) Re-run and compare the `y1` and `y4` tails again.

### 2. The Agent 3 "on the phones for 10 minutes" rule has no source in the documents I have

- **What the model does.** `simulator.py:150-155` (`on_phones3`): Agent 3 counts as on the phones for 10 minutes after its last completion. Rule 4 (lines 170-174) then starts Agent 3 on an arriving call when the queue was empty and Agents 1 and 2 are busy. The docstring cites "System description, Agent roles", which is not in `documents/`. `user_prompt.md` says Agent 3 goes back to the back office at once when nobody is waiting.
- **What the data show.** Agent 3 took arriving calls at once with Agents 1 and 2 busy and the queue empty, at gaps of 0.56, 4.7, 6.9 and 8.5 min since its last completion (callers 110, 107, 120, 124 on day 2). Agent 3 did not take callers 78 and 79 (arriving 148.60 and 148.75 on day 2), which waited 18.5 and 20.6 min after its last completion. So the cutoff lies between 8.5 and 18.5 min. The value 10 is consistent with the data; I cannot confirm it or find its source.
- **What the rule should be.** Write the window, its value, and its scope (arrivals to an empty queue only) into the description, with their source. Confirm the value from the data, which bound it between 8.5 and 18.5 min.

### 3. The window's clock across periods is not verifiable from the files I have

- `simulator.py:59-65` reads Agent 3's last completion from `state['today']['completions']`, which the driver must supply. `out_state()` does not write it, and the driver is not in `model/sim/`. The comment says times are relative to the period start. If the driver carries completions from earlier periods without converting them to the current clock, the window is wrong across period boundaries. If it supplies nothing, rule 4 never fires across periods. This was raised in round 4 and is unchanged.
- **What would settle it.** The builder or collector should show the driver code, or confirm the clock convention. A cross-period trace would confirm it.

### 4. Provenance of the fitted parameters cannot be reproduced from `data/`

- `fit.py` (updated this round) computes per-period rates from `history.jsonl`, which is not in `data/` (only `events.csv` and `outputs.csv` are). `params.json` cannot be reproduced from the data folder as it stands. The rates do match the real counts (see "What I checked"), so the values are probably right, but the collector should say where the file came from.

## What I checked

- **The arrival model is now supported by the data, and the documents must change.** `user_prompt.md` says the rate is constant over the day. The data contradict that: real arrivals in period 0 (0-30 min) total 150 across 15 days, and in period 11 (330-360 min) they total 365. The round-5 rates are exactly these counts divided by 450 (15 days x 30 min): 0.3333 and 0.8111 per minute. Period totals from the data are 150 (period 0) and 365 (period 11), and the model produces 1,521 and 3,648 over 10 runs of 15 days (expected 1,500 and 3,650). So the model's profile matches the data. **The collector should record this change to the description, with this evidence, as the decision maker's note asks.**
- **Output file.** 2400 rows (10 runs x 15 days x 16 periods).
- **Total arrivals.** 39,470 in 150 simulated days (about 263 per day), against 3945 / 15 = 263 per real day.
- **Service family and mean.** Lognormal, one distribution for all agents (`draw_service`), with the parameters in `params.json`. Round 2's mean check (3.37 min real vs 3.31 min model) still holds.
- **Wait calculation.** `start()` uses `wait = t - c['arr']` (line 141). The queue-join reset is gone (fixed in round 3); round 4's and round 5's logic is unchanged here.
- **Dispatch order.** Agents 1 and 2 first, then Agent 3 at 4 or more waiting (rule 3, lines 167-169), then rule 4. This matches the documents for rules 1-3. Callers are served first come, first served.
- **Agent 3 chaining.** An Agent 3 completion with a queue starts the next call at once (lines 187-191), as in the data.
- **Queue-length output.** `y4` is the true time-integral of the queue (`advance()`), which is correct.
- **Not checked.** The full distribution of `y2` and `y3` against the data; `service_sigma`; the source of the 10-minute value; the driver (Problem 3); arrival dispersion within periods (Problem 1); every row of the round-5 outputs.

VERDICT: PROBLEMS FOUND
