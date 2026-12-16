# Review of round 4

## Problems found

### 1. The consultation fit may be biased; the evidence is one real day, and the fit has not been checked against all real consultations

- **What the model does.** One lognormal for all consultations, with `consult.mu = 2.190` and `consult.sigma = 0.509` (`params.json`, unchanged since round 2). Its mean is exp(2.190 + 0.509²/2) = about **10.2 minutes**, and the share of consultations over 20 minutes is about **5.7%**.
- **What the real system does.** I paired each patient's server 2/3 `start` and `depart` rows for day 7 of `data/events.csv` (all 54 patients that day):
  - mean consultation **11.7 minutes** (model: 10.2);
  - **7 of 54 (13%)** over 20 minutes (model: about 5.7%);
  - mean of log durations **2.32** (model: 2.19), a difference of about 1.9 standard errors.
  - Day 7 also has consultations of 36.6 and 31.7 minutes, in the upper tail of the model.
  Earlier I also paired nine consultations from the start of day 1, with a mean of about 8 minutes. So the real durations vary from day to day, and the two days together do not settle the question.
- **Why it matters here.** Consultation length drives how long the doctor queue lasts, so a biased consultation mean or tail would shift y1, y3 and y4 on busy days. Round 4 has a smaller congestion gap than round 3, but the consultation parameters are unchanged, so this lead is still open.
- **What the rule should be.** Before changing the description, the builder or collector should pair every consultation in `data/events.csv` (about 950: one `start` and one `depart` per patient for server 2 or 3) and compare the pooled mean, the share over 20 minutes, and the log-mean and log-sd with `consult`. If the pooled fit is biased, the fitting input is wrong and the fit must be redone on paired durations. If the pooled fit is fine, the day-7 difference is day-to-day variation and the model stands.

### 2. `fit.py` still cannot be checked against the data (open since round 1)

- `model/sim/fit.py` still reads `data/history.jsonl` (line 22), which is not in the data folder. The data folder has only `events.csv` and `outputs.csv`. The script also expects `starts` (lines 79–83) and per-day `arrivals` records that the data folder does not provide.
- Round 4 adds a new parameter, `j = 7.6`, from a chi-square moment rule that uses the same missing file. I checked the arithmetic of the rule (R = 1.537, so j = (mu/16)/(R − 1) = 4.08/0.537 = 7.6), but I cannot check the inputs.
- What the rule should be: make `fit.py` read `data/events.csv` and build the daily totals, arrivals per period, `p_urgent`, the `k` and `j` parameters, and the triage and consultation durations (`depart` minus `start`, per patient and server). Then re-run it and check that the output matches `params.json`.

## What I checked

- **Round-1 and round-2 problems stay fixed.** Triage end adds the patient to the doctor queue with `q = now` (`simulator.py`, lines 227–234), and the dispatch runs afterwards (line 244). The round-4 events file has 9,669 arrivals and the doctor starts and departs, and the outputs are not blank or zero.
- **Tail of congestion, now close to the real data.** Share of the 2,400 model periods (round 4) against the 240 real periods:

  | Share of periods with | Real | Model round 3 | Model round 4 |
  |---|---|---|---|
  | y4 ≥ 3 | 20.4% | 10.8% | 16.2% |
  | y4 ≥ 6 | 10.8% | 4.0% | 6.5% |
  | y3 > 0 | 17.5% | 9.3% | 13.9% |
  | y1 blank (no start in period) | 2.9% | not counted | 3.1% |

  The remaining gap in the y4 ≥ 6 share (6.5% against 10.8%) is about the size of what 15 real days can show. The real tail sits in four days (days 7, 10, 11 and 13), so the 240 real periods are strongly correlated, and the real estimate is noisy. I did not report this as a separate problem.
- **Overall volume.** 9,669 model arrivals over 10 runs of 15 days (about 967 per 15 days) against 979 real.
- **Period factor logic.** The period factor is drawn from a gamma with shape j + N_p and rate j + D·λ·t_start (`simulator.py`, lines 161–168). At the start of a full period (t_start = 0) this is the prior, so the factor is correctly redrawn each period and has mean 1. The day factor and the period factor multiply the rate (line 177), which is the intended structure.
- **Caveat on `today`.** Both factors read the day's arrivals from `state['today']`. `state_out()` (lines 260–273) still does not write that key, and the code indexes `a[0]` on those arrivals, so the stored format matters. The round-4 results were produced, so the harness must store them in a form the code can read. I cannot see the harness, so I cannot confirm that the arrivals are carried between periods as the code assumes. The builder should confirm this.
- **Queue, class and dispatch rules.** Urgent first then longest-waiting, the nurse → Doctor 2 → Doctor 3 order, FCFS triage, one lognormal for consultations, and the y1–y4 definitions are unchanged and correct.
- **Structure.** 10 runs × 15 days × 16 periods = 2,400 rows with the right columns.

Not checked: the pooled consultation and triage fit against all real patients (one real day only); the harness's handling of `today`; and the per-period arrival rates in the model against the real counts for each period.

VERDICT: PROBLEMS FOUND
