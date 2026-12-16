# Review of round 5

## Problems found

### 1. `fit.py` cannot run on the data folder, so the round-5 parameters were not produced from the data

- **What the code does.** `fit.py` now takes arrivals from `data/events.csv`, which is the right source, but it still does two things that fail on this folder:
  - `fit()` calls `_read_history(data_dir)` first (line 68). That opens `data/history.jsonl`, which does not exist in `data/`, so the script stops with a file-not-found error before it reads anything.
  - Even with that line removed, the arrival loop reads `int(r['period'])` from `events.csv` (line 79). `events.csv` has the columns `day, time, event, id, server, cls`; it has no `period` column. The period has to be computed from `time` as `floor(time / 30)`, and the script does not do that. It would raise a `KeyError`.
- **Triage and consultation durations are still taken from `history.jsonl`** (`r.get('starts')`, lines 93–97). Nothing in the folder provides them, and the script does not pair each patient's `start` and `depart` rows in `events.csv`.
- **Evidence.** The header of `data/events.csv` is `day,time,event,id,server,cls`. There is no `history.jsonl` in `data/`.
- **What the rule should be.** Derive every input from `data/events.csv`:
  - the period of each arrival as `floor(time / 30)` (and the day from `day`);
  - the triage duration for each patient as `depart` minus `start` on server 1, and the consultation duration as `depart` minus `start` on server 2 or 3, paired by `id` and `day`;
  - `p_urgent` from the `cls` column of the `arrive` rows.
  Then re-run the script and check that its output matches `params.json`.

### 2. The round-5 model is identical to round 4, so round 5 tested nothing new

- `model/sim/params.json` has the same values as round 4 for `arrival_rate`, `k` (47.27), `j` (7.595), `p_urgent`, `triage` and `consult`.
- `model/sim/simulator.py` is unchanged from round 4.
- `model_results/round5/outputs.csv` matches `round4/outputs.csv`: the first 30 rows are identical to the last digit, and all counts (arrivals 9,669; y4 >= 6: 157; y3 > 0: 333; y4 >= 3: 388; y4 >= 1: 702; blank y1: 75) are the same.
- So the only change in round 5 is `fit.py`, and that change did not produce new parameters (see Problem 1). Either the script was not run, or its output was not saved.
- What the rule should be: after fixing Problem 1, re-run `fit.py` on `data/`, write the new `params.json`, and re-run the model. The round-5 results should differ from round 4 if the parameters changed; if they do not change, say so in the next report.

### 3. The consultation fit is still unchecked (open since round 4)

- The consultation lognormal is still `mu = 2.190`, `sigma = 0.509`, unchanged since round 2. On real day 7 the mean consultation was 11.7 minutes (model about 10.2), 13% of consultations ran over 20 minutes (model about 5.7%), and the mean log duration was 2.32 (model 2.19). This is one day, so it is a lead, not a conclusion.
- `fit.py` cannot check this, because it does not derive consultation durations from `events.csv` (Problem 1).
- What the rule should be: derive the pooled consultation durations from `events.csv` (about 950 consultations, one `start` and one `depart` each), compare the pooled mean, the share over 20 minutes and the log-mean and log-sd with `consult`, and refit if they differ.

## What I checked

- **Arrival rates per period match the real data exactly.** I counted real `arrive` rows in each 30-minute window over the 15 days: 39, 49, 61, 83, 77, 83, 68, 50, 51, 57, 79, 74, 62, 48, 60, 38 (total 979). These equal 450 × `arrival_rate[p]` in `params.json` for every period (for example, period 3: 450 × 0.1844 = 83). So the per-period rates in `params.json` are correct.
- **Urgent share.** 278 of 979 real arrivals are urgent (`cls` = U): 0.2840, matching `p_urgent` = 0.28396.
- **Day-level and period-level factors.** `k` and `j` are the parameters from rounds 3 and 4; their inputs (daily totals from `arrive` rows, chi-square for `j`) are now computed from `events.csv` in the script, but the script does not yet run (Problem 1), so I could not check that it reproduces them.
- **Queue, class and dispatch rules.** Urgent first, then longest-waiting; the nurse → Doctor 2 → Doctor 3 order; FCFS triage; one lognormal for consultations; y1–y4 definitions. All as in round 4.
- **Structure.** 10 runs × 15 days × 16 periods = 2,400 rows with the right columns.

Not checked: the triage fit against all real patients (I checked a sample of 10 patients on day 1 only in round 1), the consultation fit against all real patients (Problem 3), the harness's handling of `today`, and whether a re-run of `fit.py` would change the parameters.

VERDICT: PROBLEMS FOUND
