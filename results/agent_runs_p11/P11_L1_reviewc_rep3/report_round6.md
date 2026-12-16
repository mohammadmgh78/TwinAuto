# Review of round 6

## Problems found

### 1. Congestion falls on the wrong days

- **What the model does:** Round 6 adds a day factor to the arrival rate (`model/sim/simulator.py:160-170`, `180`). The factor is m = (A + 20) / (E + 20), where A is the number of arrivals already recorded today (`state['today']['arrivals']`) and E is the number expected before the period under the base rates. Arrivals in the period are drawn at rate base × m. The code relies on a `today` entry in the state, which the per-day driver must supply. The driver is not in `model/sim/`, so I could not check what it supplies.
- **What the real system does:** Days differ a lot in arrivals, and the congested days are the busy ones. Daily arrivals in `data/events.csv` are 63, 63, 50, 60, 60, 65, 54, 70, 62, 99, 87, 57, 70, 48, 71 (days 1 to 15): mean 65.3, SD about 13.3, against about 8.1 for a constant-rate Poisson day. So a day effect is supported. The congested data days are the busy ones: days 10 (99 arrivals), 11 (87) and 13 (70) carry most of the data's periods with a wait over 30 minutes. The quiet days, 3 (50 arrivals), 4 (60), 14 (48) and 15 (71), have almost no long waits: day 3's largest y1 is 21.5 minutes (period 4).
- **What the model does on those days:** The model reverses this.
  - Days 3, 4, 14 and 15 contain 71 periods with a wait of 30 minutes or more, across the 10 runs (about 1.8 per run-day).
  - Days 10, 11 and 13 contain only 10 such periods across the 10 runs (about 0.1 per run-day).
  - Run 1, day 3 is an example: periods 5 to 15 have y1 between 43 and 106 minutes, y3 = 1.0 and y4 between 14 and 22. The data's day 3 has no comparable period.
  - Run 7, day 15 is another: periods 6 to 15 have y1 of 37 to 86 minutes, against data day 15 where y1 never exceeds 19 minutes (its largest value is 18.8 in period 11).
- **What the rule should be:** The day effect must make the busy days busy and the quiet days quiet. The builder should check how A and E are computed, and that `state['today']` is reset at the start of each simulated day and counts only that day's arrivals. The builder should also check the sign and size of the effect by comparing, for each day, the model's arrivals and waits with the data's. The collector must describe the day effect in the description, with the daily arrival counts above, since the documents do not mention it.

### 2. Congestion is still lower than the data in aggregate

- **What the model does:** Round 6 has many more long waits than round 5, but still fewer than the data. The consultation and triage parameters are unchanged from round 5 (`model/sim/params.json`: consult mu = 2.190, sigma = 0.509, mean about 10.2 minutes).
- **What the real system does:** The real clinic has the peaks shown in the table below.
- **Evidence (counts over all periods; data 15 days × 16 = 240 periods; model 10 runs × 15 days × 16 = 2,400 periods):**

  | Statistic | Data | Model round 6 | Model per 240 periods |
  |---|---|---|---|
  | y1 ≥ 60 min | 6 (2.5%) | 47 (2.0%) | 4.7 |
  | y1 ≥ 30 min | 30 (12.5%) | 173 (7.2%) | 17.3 |
  | y3 > 0 | 23 (9.6%) | 143 (6.0%) | 14.3 |
  | y4 ≥ 5 | 31 (12.9%) | 215 (9.0%) | 21.5 |

  The model is now close on y1 ≥ 60 but still about 40% low on the others. Part of this gap is probably the same as problem 1, since the congestion is in the wrong places.
- **Likely cause (a lead, not established):** The consultation mean implied by `params.json` is about 10.2 minutes. In a hand count of about 45 consultations on day 13 (from the start and depart times at servers 2 and 3 in `data/events.csv`), the mean is about 12 minutes. The fit has not been changed since round 5. `model/sim/fit.py` reads a file that is not in `data/`, so its output cannot be reproduced here.
- **What the rule should be:** After the day effect is corrected (problem 1), the builder should refit the consultation and triage lognormals from `data/events.csv`, computing each consultation as the depart time minus the start time at servers 2 and 3, and check the fitted mean and spread against the data. Then the tail counts above should be compared again.

## What I checked

- **Triage-end and wait fixes from rounds 1 and 2:** still correct (`simulator.py:230-237`; the patient's `q` is reset to the triage-end time).
- **Priority rule:** unchanged from round 3 (urgent patients, and routine patients who have waited at least 30 minutes, first; earliest first). It fits the day-13 dispatch decisions I traced in round 3. The description still says strict urgent priority, so the collector must record the rule (see `reports/round3.md`).
- **Arrivals and urgent share:** round 6 has 9,708 arrivals (2,731 urgent, 28.1%), against 979 arrivals (278 urgent, 28.4%) in the data. Close, and consistent with the base rates.
- **Doctor starts:** 5,165 Doctor 2 and 4,340 Doctor 3 (9,505 in total), against 531 and 430 (961) in the data. Consistent in shares (54.3% and 45.7% model; 55.2% and 44.8% data).
- **Dispatch order and output definitions:** nurse, then Doctor 2, then Doctor 3; y2 routine only, y3 waits strictly above 30 minutes, y4 time-average doctor queue. Correct.
- **Documents:** `documents/user_prompt.md` does not describe the day effect, and still states strict urgent priority.
- **Not checked:** the per-day driver (not in `model/sim/`), the state carried between periods, the lognormal parameters against the full data, and the values of A and E on any given day.

VERDICT: PROBLEMS FOUND
