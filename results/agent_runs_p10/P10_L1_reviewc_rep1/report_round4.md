# Review of round 4

## Problems found

### 1. Technician 3 still takes too many repairs in the model (unchanged for four rounds)

- **What the model does.** In `model_results/round4/events.csv`, 28.2% of starts are by Technician 3: 3,542 of 12,557 starts over 10 runs × 15 days.
- **What the real system does.** In `data/events.csv`, 25.0% of starts are by Technician 3: 311 of 1,245 starts over 15 days.
- **Why it matters.** The real figure has a sampling error of about ±1.2 points, so its likely range is roughly 22.6% to 27.4%. The model's 28.2% lies outside it. The figure has barely moved over rounds 2–4 (28.7%, 28.2%, 28.2%).
- **Why the model output is the same as round 3.** The event counts for round 4 (3,542 Technician 3 starts, 9,015 Technician 1–2 starts, 12,566 arrivals, 12,425 departs) are identical to round 3. `simulator.py` is unchanged, and `params.json` has the same values as in round 3. So the round-4 model is effectively the round-3 model, and the gap has not been addressed.
- **What the rule should be.** The gap is most likely in the repair-time inputs, not in the dispatch rule (which I checked and found correct). The collector should first check the repair-time parameters against the real data: compute each real repair as depart time minus start time for each (day, id, server), using the `time` column (already on the day clock), and compare the per-type mean and spread of log repair time with `params.json`. If the real repairs are shorter than the model's, the specialists are busy less of the time in the real shop and Technician 3 takes fewer jobs, which is the direction of the gap. Also compare the Technician 3 share per job type in the real and model data, to see whether the gap is concentrated in one type.

### 2. `fit.py` still cannot run on `data/`, so `params.json` cannot be reproduced

- **What the code does.** `fit()` calls `_read_history(data_dir)` unconditionally (line 49). That function opens `history.jsonl` (line 30).
- **Effect.** `data/` contains only `events.csv` and `outputs.csv`. So `fit()` raises `FileNotFoundError` on the data folder, before any of the new code that handles a missing `period` column or a `type` column runs. The round-4 changes (lines 54–97) are therefore not exercised on `data/`.
- **Evidence the parameters are not reproducible.** `params.json` has the same values as in round 3, which I also could not reproduce from `data/`. The values were produced from some other input that is not in this folder.
- **What the rule should be.** Read `history.jsonl` only if it exists, or drop it from the fit entirely, since `events.csv` now provides all the information (day, id, type on arrive rows, start and depart times). Then run the fit on `data/` and write the resulting values to `params.json`. Report the result in the next round, so the parameters can be checked against the real data as in problem 1.

## What I checked

- **Arrival rates (spot check, from round 3).** Real arrivals in period 0 number 51 over 15 days (rate 0.113 per minute, matching `arrival_rate[0]`). Real arrivals in period 11 number 129 (rate 0.287, matching `arrival_rate[11]`). The rates agree for these two periods. I did not check the others.
- **Repair-time parameters.** Not verified: `fit.py` cannot produce them from `data/` (problem 2).
- **Simulator logic (`simulator.py`).**
  - Completed jobs leave the shop; the round-1 re-queue bug stays fixed (lines 171–176).
  - Dispatch goes in the order server 1, 2, 3 (lines 76–88). Each technician takes only jobs it can repair (`CAN`, line 17).
  - Type-C jobs are taken first, then the oldest job (ties by id) (lines 67–73). This matches the description.
  - Technician 3 is used only when no specialist is free. In the real data, job 4 (type B) starts with Technician 3 at 22.71 min, because Technician 2 is busy with job 3, which started at 20.69 min.
  - Completions are handled before arrivals at the same instant (lines 159–160).
  - There are no breaks, the queue is unlimited, and repairs are not interrupted.
- **Counts.** 12,566 arrivals, 12,557 starts and 12,425 departs over 150 run-days. Starts match arrivals, and the departs are a little lower, as expected for jobs still in repair at the end of each day.
- **Stability.** No y1 value in round 4 is 100 minutes or more.
- **Output definitions.** y1, y2, y3 and y4 match the definitions in `CLAUDE.md`.
- **Not checked.** I could not run the model. I did not compare per-period outputs or per-type repair-time distributions in full.

VERDICT: PROBLEMS FOUND
