**Round 8: the description was not changed, so the model was not rebuilt or reviewed again. The round 7 report below still stands.**

**Round 7: the description was not changed, so the model was not rebuilt or reviewed again. The round 6 report below still stands.**

**Round 6: the description was not changed, so the model was not rebuilt or reviewed again. The round 5 report below still stands.**

# Review of round 5

## Problems found

### 1. Technician 3 still takes too many repairs in the model (unchanged for five rounds)

- **What the model does.** In `model_results/round5/events.csv`, 28.2% of starts are by Technician 3: 3,542 of 12,557 starts over 10 runs × 15 days.
- **What the real system does.** In `data/events.csv`, 25.0% of starts are by Technician 3: 311 of 1,245 starts over 15 days.
- **Why it matters.** The real figure has a sampling error of about ±1.2 points, so its likely range is roughly 22.6% to 27.4%. The model's 28.2% lies outside it. The figure has not moved since round 2 (28.7%, then 28.2% in rounds 3, 4 and 5).
- **Why the output has not changed.** The event counts in round 5 (3,542 Technician 3 starts, 9,015 Technician 1–2 starts, 12,566 arrivals, 12,425 departs) are identical to rounds 3 and 4. `simulator.py` is unchanged, and `params.json` has the same values as in round 3. So the model output is the same as before, and the gap has not been addressed.
- **What the rule should be.** The gap is most likely in the repair-time inputs, not the dispatch rule (which I checked and found correct). The collector should:
  1. Re-run `fit.py` on `data/` and write the result to `params.json`. (See problem 2.)
  2. Compare the real repair times with the new parameters. Each real repair is depart time minus start time for each (day, id, server), on the `time` column (already on the day clock). Compare the per-type mean and spread of log repair time with `params.json`.
  3. Compare the Technician 3 share per job type in the real and model data, to see whether the gap is concentrated in one type.
  If the real repairs are shorter than the model's, the specialists are busy less of the time in the real shop, and Technician 3 takes fewer jobs. That is the direction of the gap.

### 2. `params.json` has not been regenerated from `data/`

- **What changed.** `fit.py` now runs on `data/`. `history.jsonl` is read only if `events.csv` has no `type` column (lines 84–88), and `events.csv` has one, so the fit no longer raises `FileNotFoundError`. The arrival rate uses `floor(time / 30)` (lines 62–63), and repair time uses the `time` column on the day clock (line 94). These changes are correct for the data layout.
- **What has not happened.** `params.json` has the same values as in rounds 3 and 4. So nobody has shown that the fit run on `data/` produces these values. I cannot run the fit, so I cannot check its output here.
- **What the rule should be.** Run `python model/sim/fit.py` (with the default data path) and write the output to `params.json`. Report the new values, so the repair-time parameters can be checked against the real data as in problem 1.

## What I checked

- **Arrival rates (spot check, from round 3).** Real arrivals in period 0 number 51 over 15 days, a rate of 0.113 per minute, matching `arrival_rate[0]`. Real arrivals in period 11 number 129, a rate of 0.287, matching `arrival_rate[11]`. I did not check the other periods.
- **Repair-time parameters.** Not verified (problem 2).
- **Simulator logic (`simulator.py`).**
  - Completed jobs leave the shop; the round-1 re-queue bug stays fixed (lines 171–176).
  - Dispatch goes in the order server 1, 2, 3 (lines 76–88). Each technician takes only jobs it can repair (`CAN`, line 17).
  - Type-C jobs are taken first, then the oldest job (ties by id) (lines 67–73). This matches the description.
  - Technician 3 is used only when no specialist is free. In the real data, job 4 (type B) starts with Technician 3 at 22.71 min, because Technician 2 is busy with job 3, which started at 20.69 min.
  - Completions are handled before arrivals at the same instant (lines 159–160).
  - There are no breaks, the queue is unlimited, and repairs are not interrupted.
- **Counts.** Starts match arrivals (12,557 and 12,566), and the departs are a little lower (12,425), as expected for jobs still in repair at the end of each day.
- **Stability.** No y1 value in round 5 is 100 minutes or more.
- **Output definitions.** y1, y2, y3 and y4 match the definitions in `CLAUDE.md`.
- **Not checked.** I could not run the model or the fit. I did not compare per-period outputs or per-type repair-time distributions in full.

VERDICT: PROBLEMS FOUND
