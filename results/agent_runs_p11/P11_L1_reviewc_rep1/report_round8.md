**Round 8: the description was not changed, so the model was not rebuilt or reviewed again. The round 7 report below still stands.**

# Review of round 7

## Problems found

### 1. `fit.py` still cannot run on the data folder, and `params.json` now differs from anything the script can produce

- **The script still fails before it reads the data.** `fit()` calls `_read_history(data_dir)` (line 68), which opens `data/history.jsonl`. That file is not in `data/`, so the run stops with a file-not-found error.
- **The period column is still read from `events.csv`.** Lines 81 and 104 use `int(r['period'])`. `data/events.csv` has the columns `day, time, event, id, server, cls` and no `period` column, so these lines raise a `KeyError`. Round 7 added a second use of the same missing column (absolute time = 30 × period + time), so the problem is now in two places.
- **The durations logic is the right idea.** The new block (lines 94–118) pairs `start` and `depart` by `(day, id, server)` and takes the difference. Once the period is computed as `floor(time / 30)` and the history read is removed, it should give the durations I asked for in round 5.
- **`params.json` changed, but nothing in the folder can produce the change.** Triage `mu` went from 1.05317 to 1.05272 and `sigma` from 0.38745 to 0.38602. Consultation `mu` went from 2.18997 to 2.18811 and `sigma` from 0.50942 to 0.51015. The arrival rates, `k`, `j` and `p_urgent` are unchanged. The new values must have come from a run of some version of `fit.py` that I cannot see, so I cannot check where they came from.
- **Results confirm the new parameters were used.** The round-7 outputs differ from round 6 in the third and fourth decimals (for example, run 1 day 1 period 5: y1 7.4148 against 7.4403 before), so the simulator read the new `params.json`.
- What the rule should be: remove the `history.jsonl` read; compute `period = floor(time / 30)` for each `arrive`, `start` and `depart` row; re-run `fit.py` on `data/`; and check that its output matches the `params.json` in `model/sim/`. If it does not match, say which parameters differ and why.

### 2. The consultation fit is still not checked against all real consultations (open since round 4)

- The consultation lognormal is now `mu` = 2.1881, `sigma` = 0.5102 (mean about 10.2 minutes). On real day 7, the mean consultation was 11.7 minutes, 13% of consultations ran over 20 minutes (the model gives about 6%), and the mean log duration was 2.32 (the model gives 2.19). This is one day, so it is a lead, not a conclusion.
- The change in round 7 is too small to address the lead. The fit was not checked against the full set of about 950 real consultations (one `start` and one `depart` each), because `fit.py` cannot run (Problem 1).
- What the rule should be: once `fit.py` runs, compare the pooled consultation mean, the share over 20 minutes, and the log-mean and log-sd with `consult`, and refit or document the difference.

### 3. Congestion tail still a little below the real data (monitor, not a separate problem)

- Round 7: 193 of 2,400 periods (8.0%) have y4 ≥ 6. The real figure is 26 of 240 (10.8%). Round 6 was 157 (6.5%). Within 15 real days this is the same gap as in round 4, and it is within the noise of the real sample, so I have not reported it as a separate problem. Re-check it after Problems 1 and 2 are fixed.

## What I checked

- **Arrival rates per period and urgent share.** Unchanged from round 5 and still correct: the real 15-day counts per 30-minute period (39, 49, 61, 83, 77, 83, 68, 50, 51, 57, 79, 74, 62, 48, 60, 38; total 979) equal 450 × `arrival_rate[p]`. The urgent share is 278 of 979 = 0.2840, matching `p_urgent`.
- **Model arrival volume.** 9,763 model arrivals over 10 runs of 15 days (about 976 per 15 days) against 979 real. The round-7 total differs from round 6 (9,669) because the random draws change with the new service parameters; this is within the run-to-run variation.
- **Triage and consultation durations in `fit.py`.** The pairing logic is correct in principle (Problem 1), and the triage and consultation fits are plausible: the triage mean is about 3.1 minutes, matching the spot-check in round 1 (2.05 to 4.31 minutes, mean about 3.1).
- **Queue, class and dispatch rules.** Urgent first, then longest-waiting; the nurse → Doctor 2 → Doctor 3 order; FCFS triage; one lognormal for consultations; the y1–y4 definitions. All unchanged and correct.
- **Structure.** 10 runs × 15 days × 16 periods = 2,400 rows with the right columns.

Not checked: the pooled triage and consultation fit against all real patients (Problem 2); whether the round-7 parameters can be reproduced (Problem 1); the harness's handling of `today`.

VERDICT: PROBLEMS FOUND
