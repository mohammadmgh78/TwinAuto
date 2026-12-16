# Review of round 3

## Problems found

### 1. The congested tail is still too rare, although the day-level demand factor helped

- **What the model does.** Round 3 adds a daily gamma demand factor D (mean 1, shape k = 47.3, `params.json`), so the arrival rate in each period is D times the base rate (`simulator.py`, `_make_arrivals`, lines 150-182). This is a valid way to add day-to-day overdispersion.
- **What the real system does.** The real outputs have many more congested periods than the model:

  | Share of 30-minute periods with | Real (240 periods) | Model round 2 (2,400) | Model round 3 (2,400) |
  |---|---|---|---|
  | y4 >= 3 (patients waiting) | 49 (20.4%) | 218 (9.1%) | 259 (10.8%) |
  | y4 >= 6 | 26 (10.8%) | 30 (1.3%) | 95 (4.0%) |
  | y3 > 0 (someone waited over 30 min) | 42 (17.5%) | 179 (7.5%) | 224 (9.3%) |

  The demand factor moved the model in the right direction (the y4 >= 6 share went from 1.3% to 4.0%), but it is still far from the real 10.8%. The total volume is right (9,642 arrivals over 10 runs of 15 days, against 979 real), so the gap is in how the load is spread over time and in the service times, not in the volume.
- **Evidence that the service times may be the cause (one day, not conclusive).** Real day 7 had only 54 arrivals, which is an ordinary day, but it shows a long congestion spell in periods 5–10 (y1 up to 43 minutes, y4 up to 6.4). I paired each patient's `start` and `depart` rows for server 2/3 on day 7 (all 54 patients):
  - mean consultation: **11.7 minutes** (model: exp(2.19 + 0.51²/2) = about **10.2**);
  - share over 20 minutes: **7 of 54 (13%)** (model lognormal: about **5.7%**);
  - mean of log durations: **2.32** (model mu: **2.19**). The difference is about 1.9 standard errors, so this is a lead, not proof.
  Day 7 also has the 36.6-minute consultation (patient 17) and the 31.7-minute one (patient 49), which are in the upper tail of the model.
- **What the rule should be.** Do not change the description yet; first check the consultation fit against all real consultations, not one day. The builder should pair every patient's server 2/3 `start` and `depart` rows in `data/events.csv` (about 950 consultations), and compare the pooled mean, the share over 20 minutes, and the log-mean and log-sd with the fitted `consult` parameters. If the pooled lognormal fit is biased, the fitting input is wrong; the fit should be redone on that input. If the pooled fit is fine, the tail gap comes from elsewhere (for example, within-day timing of arrivals), and the collector should record that the model understates congestion on busy days.

### 2. `fit.py` still cannot be checked against the data (open since round 1)

- `model/sim/fit.py` still reads `data/history.jsonl` (line 22), and `data/` still has only `events.csv` and `outputs.csv`. The script now also reads a `starts` list with `server` and `service` per record (lines 79-83), and `arrivals` per record, which the data folder does not provide.
- Because of this, `params.json` cannot be reproduced from the files in the reviewer folder. The round-3 fit adds a new parameter, `k`, from the same missing file, so it cannot be checked either.
- What the rule should be: make `fit.py` read `data/events.csv` and build the daily totals, arrivals per period, `p_urgent`, and the triage and consultation durations (`depart` minus `start` for each patient, per server) from it. Then re-run it and check that the output matches `params.json`.

## What I checked

- **Round-2 problem is fixed.** Patients join the doctor queue at triage end with `q = now` (`simulator.py`, lines 218-225). Round-3 events have doctor starts, and outputs are no longer blank or zero.
- **Demand factor logic.** The daily factor is drawn from the gamma posterior given the arrivals already seen in the day and the exposure so far: shape k + N, rate k + E, where N is the count of arrivals so far and E is the base-rate exposure in minutes (lines 151-159). This is the correct conjugate update for a gamma-Poisson day factor, so the period-level predictive is correct. **Caveat:** the code reads the day's arrivals from `state['today']`, but `state_out()` (lines 251-264) does not write that key. I cannot see the harness, so I cannot confirm that `today` is carried between periods. If it is not, the factor is redrawn from its prior in every period and the day-level correlation is lost. The rise in the tail suggests it works, but the builder should confirm this in the harness.
- **Shape k.** The 15 real daily totals are 63, 63, 50, 60, 60, 65, 54, 70, 62, 99, 87, 57, 70, 48, 71 (sum 979). Their mean is 65.3 and their sample variance is about 178, against 65 for a pure Poisson. The method-of-moments value is about k = 38; the fitted k = 47 is in the same range given 15 days. I did not report it as a problem.
- **Day 10 surge is not reproduced.** Real day 10 had 99 arrivals. The model's day-10 totals across 10 runs are 52–75 (mean 64). With k = 47, a day with 99 arrivals has probability of roughly 0.3%, so this is consistent with the model, but the real day is an outlier.
- **Queue, class and dispatch rules.** Urgent-first then longest-waiting, the nurse, Doctor 2, Doctor 3 order, FCFS triage, one lognormal for consultations, and the y1–y4 definitions are all as in the earlier rounds and unchanged in round 3.
- **Structure of the results.** 10 runs x 15 days x 16 periods = 2,400 rows with the right columns.

Not checked: the pooled consultation and triage fit against all real patients (I checked one day, day 7, in full); the harness behaviour for `today` (not visible to me); and the per-period arrival shape of the model against the real data.

VERDICT: PROBLEMS FOUND
