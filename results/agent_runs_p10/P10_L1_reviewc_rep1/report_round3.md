# Review of round 3

## Problems found

### 1. Technician 3 still takes too many repairs in the model (unchanged from round 2)

- **What the model does.** In `model_results/round3/events.csv`, 28.2% of starts are by Technician 3: 3,542 of 12,557 starts over 10 runs × 15 days. Round 2 was 28.7%.
- **What the real system does.** In `data/events.csv`, 25.0% of starts are by Technician 3: 311 of 1,245 starts over 15 days.
- **Why it matters.** The real share has a sampling error of about ±1.2 points, so its likely range is roughly 22.6% to 27.4%. The model's 28.2% lies outside it. The change from round 2 is small, so the cause is not in the dispatch rule, which I checked and which is correct (see below).
- **What the rule should be.** Find the source of the gap. Compare the real repair times by type (depart minus start for each id in `data/events.csv`, on the day clock) with the fitted lognormal parameters in `params.json`. Also compare the real and model Technician 3 shares per type of job. The fit should be checked first, because round 3 has fixed the rate estimate but not the repair-time estimate (see problem 2). If the model's specialists stay busy too long, Technician 3 takes too many jobs.

### 2. `fit.py` still cannot be run on `data/`, so `params.json` cannot be reproduced

- **What the code does.** `fit.py` reads `history.jsonl` for the job types (line 27), and it reads `events.csv` for the arrivals and repair times.
- **Three faults in the code.**
  - `history.jsonl` is not in `data/`. The job type of each id is taken from it (lines 67–70), so `fit()` raises `FileNotFoundError` on the data folder as it is.
  - The arrival count uses `int(e["period"])` (line 55). `data/events.csv` has no `period` column (its header is `day,time,event,id,server,type`), so this would raise `KeyError`.
  - The repair-time clock is `time + 30 * period` (line 76). In `data/events.csv` the `time` column is already the day clock: every value is below 480, and the header says time is minutes from the start of the day. Adding 30 × period would count the time twice, which would give wrong repair times. Use `time` directly.
- **Evidence the parameters are not reproducible.** `params.json` changed from round 2 (mean log repair time for type A: 2.0115 → 2.0107; type B: 2.4790 → 2.4680; type C: 1.6439 → 1.6375), but the code cannot produce these values from `data/`. So the parameters were fitted from some other input that is not in this folder.
- **What the rule should be.** Make `fit.py` run from `data/` alone, without `history.jsonl` and without a `period` column. Compute period from `time` (period = floor(time / 30)) for the arrival rates. Take the job type from the `type` column of each `arrive` row, keyed by (day, id). Compute repair time as depart time minus start time, on `time`, for each (day, id, server). Then write `params.json` from that output.

## What I checked

- **Arrival rates (spot check).** Real arrivals in period 0 (times 0–30 min) number 51 over 15 days, which is 3.4 per day, a rate of 0.113 per minute. This matches `arrival_rate[0]` = 0.1133. Real arrivals in period 11 (times 330–360 min) number 129, which is 8.6 per day, a rate of 0.287. This matches `arrival_rate[11]` = 0.2867. The per-period rates are therefore consistent with the real data for these two periods. I did not check the other periods.
- **Repair-time parameters.** I have not verified them, because problem 2 means the fit cannot be reproduced from `data/`.
- **Simulator logic (`simulator.py`, unchanged from round 2).**
  - The re-queue bug from round 1 remains fixed. Completed jobs leave the shop (lines 171–176).
  - Dispatch goes in the order server 1, 2, 3 (lines 76–88). Each technician takes jobs it can repair (`CAN`, line 17).
  - Type-C jobs go first, then the oldest job (ties by id) (lines 67–73). This matches the description.
  - Technician 3 is used only when no specialist is free. In the real data, job 4 (type B) starts with Technician 3 at 22.71 min, because Technician 2 is busy with job 3, which started at 20.69 min.
  - Completions are handled before arrivals at the same instant (lines 159–160).
  - There are no breaks, the queue is unlimited, and repairs are not interrupted.
- **Counts in round 3.** 12,566 arrivals, 12,557 starts and 12,425 departs over 150 run-days. Starts match arrivals, and the departs are a little lower, as expected for jobs still in repair at the end of the day.
- **Stability of the outputs.** No y1 value in round 3 is 100 minutes or more, so the queue does not blow up as it did in round 1.
- **Output definitions.** y1, y2, y3 and y4 are computed as the definitions in `CLAUDE.md` require.
- **Not checked.** I could not run the model, so the outputs are used as recorded. I did not compare the per-period values or the per-type repair-time distributions in full.

VERDICT: PROBLEMS FOUND
