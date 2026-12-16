# Review of round 8

## Problems found

### 1. Congestion still falls on the wrong days (unchanged since round 6)

- **What the model does:** Round 8 gives the same results as rounds 6 and 7. The code in `model/sim/simulator.py` and the parameters in `model/sim/params.json` are unchanged, including the day factor m = (A + 20) / (E + 20) on the arrival rate (`simulator.py:160-170`, `180`). The outputs match: the summary counts are identical to rounds 6 and 7, and run 1, day 3, periods 5, 10 and 15 are identical (y1 = 43.7, 106.5 and 98.4 minutes).
- **What the real system does:** Days differ in arrivals (`data/events.csv`: 63, 63, 50, 60, 60, 65, 54, 70, 62, 99, 87, 57, 70, 48, 71 for days 1 to 15; mean 65.3, SD about 13.3, against about 8.1 for a constant-rate Poisson day). The congested data days are the busy ones: days 10, 11 and 13 carry most of the data's periods with a wait of 30 minutes or more. The quiet days (3, 4, 14, 15) have almost none. Day 3's largest y1 is 21.5 minutes (period 4).
- **Evidence (counts across the 10 runs):**
  - Days 3, 4, 14 and 15 contain 71 periods with y1 of 30 minutes or more (about 1.8 per run-day).
  - Days 10, 11 and 13 contain 10 such periods (about 0.1 per run-day).
  - Run 1, day 3 has y1 of 43 to 106 minutes in periods 5 to 15, y3 = 1.0 and y4 of 14 to 22, where the data's day 3 never exceeds 22 minutes.
- **What the rule should be:** The day effect must make the busy days busy and the quiet days quiet. The builder should check how A and E are computed, and that `state['today']` is reset at the start of each simulated day and counts only that day's arrivals. The builder should also compare each day's model arrivals and waits with the data's. The collector must describe the day effect in the description, with the daily arrival counts above, since the documents do not mention it.

### 2. Congestion is still lower than the data overall (unchanged since round 6)

- **What the model does:** The consultation and triage parameters are unchanged since round 5 (`params.json`: consult mu = 2.190, sigma = 0.509, mean about 10.2 minutes).
- **What the real system does:** The real clinic has more long waits than the model.
- **Evidence (counts over all periods; data 15 days × 16 = 240 periods; model 10 runs × 15 days × 16 = 2,400 periods):**

  | Statistic | Data | Model round 8 | Model per 240 periods |
  |---|---|---|---|
  | y1 ≥ 60 min | 6 (2.5%) | 47 (2.0%) | 4.7 |
  | y1 ≥ 30 min | 30 (12.5%) | 173 (7.2%) | 17.3 |
  | y3 > 0 | 23 (9.6%) | 143 (6.0%) | 14.3 |
  | y4 ≥ 5 | 31 (12.9%) | 215 (9.0%) | 21.5 |

- **Likely cause (a lead, not established):** In a hand count of about 45 consultations on day 13 (from the start and depart times at servers 2 and 3 in `data/events.csv`), the mean is about 12 minutes, against the model's 10.2. The fit has not been changed. `model/sim/fit.py` reads `data/history.jsonl`, which is not in `data/`, so the parameters cannot be reproduced here.
- **What the rule should be:** After the day effect is corrected (problem 1), the builder should refit the consultation and triage lognormals from `data/events.csv`, computing each consultation as the depart time minus the start time at servers 2 and 3, and check the fitted mean and spread against the data. Then compare the tail counts above again.

## What I checked

- **Triage-end and wait fixes from rounds 1 and 2:** still correct (`simulator.py:230-237`).
- **Priority rule:** unchanged from round 3 (urgent patients, and routine patients who have waited at least 30 minutes, first; earliest first). It fits the day-13 dispatch decisions I traced in round 3. The description still says strict urgent priority, so the collector must record the rule (see `reports/round3.md`).
- **Arrivals and urgent share:** 9,708 arrivals (2,731 urgent, 28.1%), against 979 (278 urgent, 28.4%) in the data. Consistent with the base rates.
- **Doctor starts:** 5,165 Doctor 2 and 4,340 Doctor 3 (9,505), against 531 and 430 (961) in the data. Shares consistent (54.3% and 45.7% model; 55.2% and 44.8% data).
- **Dispatch order and output definitions:** nurse, then Doctor 2, then Doctor 3; y2 routine only, y3 waits strictly above 30 minutes, y4 time-average doctor queue. Correct.
- **Documents:** `documents/user_prompt.md` does not describe the day effect and still states strict urgent priority.
- **Process:** rounds 6, 7 and 8 have produced identical results, so the two problems above have not been acted on for three rounds. The builder needs to change the code, and the collector needs to update the description, for the next round to differ.
- **Not checked:** the per-day driver (not in `model/sim/`), the state carried between periods, the value of A on any given day, and the lognormal parameters against the full data.

VERDICT: PROBLEMS FOUND
