# Review of round 6

## Problems found

### 1. `fit.py` still cannot run on the data folder (same defects as round 5)

- **What the code does.** `fit()` still calls `_read_history(data_dir)` unconditionally (line 68). That opens `data/history.jsonl`, which is not in `data/`, so the script stops with a file-not-found error before it reads anything.
- **The period column is still read from `events.csv`** (line 81: `int(r['period'])`). `data/events.csv` has the columns `day, time, event, id, server, cls` and no `period` column. The period must be computed as `floor(time / 30)`.
- **Triage and consultation durations are still read from `history.jsonl`** (`r.get('starts')`, lines 95–99). Nothing in the folder provides them. The script does not pair each patient's `start` and `depart` rows in `events.csv` by `day` and `id`.
- **The new comment (lines 73–74) is not matched by the code.** It says days come from "history.jsonl (16 lines per day) and events.csv". `history.jsonl` does not exist, so only the `events.csv` branch could ever run, and that branch fails on the `period` column.
- **What the rule should be.** Remove every reference to `history.jsonl`. Derive:
  - the period of each arrival as `floor(time / 30)`, and the day from `day`;
  - each patient's triage duration as `depart` minus `start` on server 1, and consultation duration as `depart` minus `start` on server 2 or 3, paired by `day` and `id`;
  - `p_urgent` from the `cls` column of the `arrive` rows.
  Then run it on `data/`, write `params.json`, and compare it with the file in `model/sim/`.

### 2. The round-6 model is identical to rounds 4 and 5, so round 6 tested nothing new

- `params.json` is unchanged from round 4: the same `arrival_rate`, `k` = 47.27, `j` = 7.595, `p_urgent`, `triage` and `consult`.
- `simulator.py` is unchanged from round 4.
- `model_results/round6/outputs.csv` matches the earlier rounds: the first 30 rows are identical to `round4` and `round5`, and the counts are the same (9,669 arrivals; y4 >= 6 in 157 periods; 2,400 rows).
- Round 6 therefore reproduces the round-4 model, which I reviewed in `reports/round4.md`. The round-6 change to `fit.py` did not produce new parameters, because the script cannot run (Problem 1).
- What the rule should be: after Problem 1 is fixed, re-run `fit.py` on `data/`, save the new `params.json`, and re-run the model. If the parameters change, the results should change too; if they do not, say so in the next report.

### 3. The consultation fit is still unchecked (open since round 4)

- The consultation lognormal is still `mu` = 2.190 and `sigma` = 0.509, unchanged since round 2. On real day 7, the mean consultation was 11.7 minutes (model about 10.2), 13% of consultations ran over 20 minutes (model about 5.7%), and the mean log duration was 2.32 (model 2.19). This is one day, so it is a lead, not a conclusion.
- The fit cannot check this, because it does not derive consultation durations from `events.csv` (Problem 1).
- What the rule should be: pair all consultations in `data/events.csv` (about 950, one `start` and one `depart` each), compare the pooled mean, the share over 20 minutes, and the log-mean and log-sd with `consult`, and refit if they differ.

## What I checked

- **Arrival rates per period match the real data** (checked in round 5 and unchanged since). The 15-day real counts per 30-minute period are 39, 49, 61, 83, 77, 83, 68, 50, 51, 57, 79, 74, 62, 48, 60, 38 (total 979). These equal 450 × `arrival_rate[p]` for each period.
- **Urgent share.** 278 of 979 real arrivals are urgent (0.2840), matching `p_urgent` = 0.28396.
- **Queue, class and dispatch rules.** Urgent first, then longest-waiting; the nurse → Doctor 2 → Doctor 3 order; FCFS triage; one lognormal for consultations; y1–y4 definitions. All unchanged and correct (see `reports/round4.md`).
- **Structure.** 10 runs × 15 days × 16 periods = 2,400 rows with the right columns.

Not checked: the triage fit against all real patients (I checked a sample of 10 on day 1 in round 1); the consultation fit against all real patients (Problem 3); the harness's handling of `today`; and whether a working `fit.py` would reproduce the current parameters.

VERDICT: PROBLEMS FOUND
