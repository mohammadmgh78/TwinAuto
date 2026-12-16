# Round 6 review

Scope: `model/sim/` (simulator.py, fit.py, params.json, round-6 code), `model_results/round6/` (10 runs x 15 days), compared with `data/` and `documents/`. Earlier reports: `reports/round1.md` to `reports/round5.md`.

## Problems found

### 1. The model is still less congested than the real help desk, though much closer (cause not established)

- **What the model does.** Unchanged from round 5: 16 period-specific arrival rates (`params.json` `arrival_rates`, used at `simulator.py:248`), Poisson arrivals within each period, lognormal service, and Agent 3 rules 3 and 4 with the 10-minute window.
- **Evidence.**
  - Periods with mean wait `y1` >= 2 min: 515 of 2400 model period-rows (21.5%). In the data, 64 of 240 (26.7%).
  - Periods with time-average queue `y4` >= 2: 284 of 2400 (11.8%). In the data, 45 of 240 (18.8%).
  - These counts match round 5 exactly, and the first rows of the outputs are identical (run 1, day 1, periods 0-12).
- **Candidates not yet tested.**
  - *Arrival burstiness within a period.* Real calls cluster; for example, seven calls arrive between 91.64 and 92.37 min on day 2. The model's arrivals are Poisson within each period, so they cannot produce such clusters. Clustering would lengthen tail queues, which matches the remaining gap.
  - *Rule 4's scope.* Rule 4 lets Agent 3 take a call only when the queue was empty at the arrival. I have not found a real case in the data I read that tests whether Agent 3 takes calls while 1-3 are waiting.
- **What would settle it.** (a) Compare the variance of real arrival counts per 5-minute block with a Poisson model with the same rate in each block (variance vs mean). If the real variance is much larger, the arrival model needs a clustered process, which the documents do not describe. (b) Find a real arrival that waits while Agent 3 has been on the phones within 10 minutes and 1-3 are waiting, to test rule 4's scope. (c) Re-run and compare the `y1` and `y4` tails again.

### 2. The 10-minute Agent 3 window still has no source in the documents I have

- **What the model does.** `simulator.py:18-20` now defines `ON_PHONES_AFTER_CALL_MINUTES = 10.0` as "a fixed value of the model (not fitted)", citing "System description, Agent roles". The same citation appears in the docstring of `on_phones3` (lines 153-155). That description is not in `documents/`, which holds only `user_prompt.md` and the decision-maker note. `user_prompt.md` says Agent 3 goes back to the back office at once when nobody is waiting.
- **What the data show.** Agent 3 took arriving calls at once with Agents 1 and 2 busy and the queue empty, at gaps of 0.56, 4.7, 6.9 and 8.5 min since its last completion (callers 110, 107, 120, 124 on day 2). Agent 3 did not take callers 78 and 79 (arriving 148.60 and 148.75 on day 2), which waited 18.5 and 20.6 min after its last completion. So the cutoff lies between 8.5 and 18.5 min. The value 10 is consistent with the data; I cannot confirm it or find its source.
- **What the rule should be.** Write the window, its value and its scope (arrivals to an empty queue only) into the description, with their source. Confirm the value from the data, which bound it between 8.5 and 18.5 min. The code's comment should cite the source actually used.

### 3. The window's clock across periods is not verifiable from the files I have

- `simulator.py:62-68` reads Agent 3's last completion from `state['today']['completions']`, which the driver must supply. `out_state()` does not write it, and the driver is not in `model/sim/`. The comment says times are relative to the period start. If the driver carries completions from earlier periods without converting them to the current clock, the window is wrong across period boundaries. If it supplies nothing, rule 4 never fires across periods. Raised in round 4 and unchanged.
- **What would settle it.** The builder or collector should show the driver code, or confirm the clock convention. A cross-period trace would confirm it.

### 4. Provenance of the fitted parameters cannot be reproduced from `data/`

- `fit.py` computes per-period rates from `history.jsonl`, which is not in `data/` (only `events.csv` and `outputs.csv` are). So `params.json` cannot be reproduced from the data folder as it stands. The rates match the real counts (round 5 report), so the values are probably right, but the collector should say where the file came from.

## What I checked

- **Arrival model.** The round-5 change (16 period rates) is supported by the data, and round 6 keeps it. Real arrivals in period 0 total 150 across 15 days, and in period 11, 365. The rates are these counts over 450 (15 days x 30 min). The model's arrivals are 1,521 (period 0) and 3,648 (period 11) across 10 runs, against expected 1,500 and 3,650. `user_prompt.md` still says the rate is constant over the day, which the data contradict. The collector should record this change in the description, as the decision-maker note asks (round 5 report).
- **Output file.** 2400 rows (10 runs x 15 days x 16 periods). Identical to round 5 in the rows I compared.
- **Total arrivals.** 39,470 in 150 simulated days (about 263 per day), against 3945 / 15 = 263 per real day.
- **Service family and mean.** Lognormal, one distribution for all agents (`draw_service`), with the parameters in `params.json`. Round 2's mean check (3.37 min real vs 3.31 min model) still holds.
- **Wait calculation.** `start()` uses `wait = t - c['arr']` (line 144). The queue-join reset is gone (fixed in round 3).
- **Dispatch order.** Agents 1 and 2 first, then Agent 3 at 4 or more waiting (rule 3, lines 171-173), then rule 4 (lines 175-178). This matches the documents for rules 1-3. Callers are served first come, first served.
- **Agent 3 chaining.** An Agent 3 completion with a queue starts the next call at once (lines 193-197), as in the data.
- **Queue-length output.** `y4` is the true time-integral of the queue (`advance()`), which is correct.
- **Not checked.** The full distribution of `y2` and `y3` against the data; `service_sigma`; the source of the 10-minute value (Problem 2); the driver (Problem 3); arrival dispersion within periods (Problem 1); every row of the round-6 outputs.

VERDICT: PROBLEMS FOUND
