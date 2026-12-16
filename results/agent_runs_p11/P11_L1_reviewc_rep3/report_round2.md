# Review of round 2

## Problems found

### 1. The urgent-first rule for doctors is contradicted by the recorded clinic

- **What the model does:** Each time a doctor is free, the model gives them the urgent patient who has been waiting longest, and routine patients only when no urgent patient is in the doctor queue (`model/sim/simulator.py:136-146`, key `(0 if U else 1, q, id)`). This is the rule in `documents/user_prompt.md` (rule 3).
- **What the real system does:** In the recorded data, routine patients are seen while urgent patients are waiting. Day 13 of `data/events.csv` (times in minutes from the start of the day; the queue entry time is the triage-end time, which is when the patient joins the doctor queue):
  - 171.55: Doctor 3 takes routine patient 24 (joined the queue at 130.16). Urgent patients 28 (joined 144.43), 31 (161.13) and 33 (170.03) are all waiting.
  - 214.49: Doctor 3 takes routine patient 30 (joined 157.82). Urgent patient 38 (joined 187.09) is waiting.
  - 229.36: Doctor 2 takes routine patient 32 (joined 166.31). Urgent patient 38 is waiting.
  - 262.68: Doctor 3 takes routine patient 37 (joined 181.72). Urgent patient 38 is waiting.
  - 274.82, 293.53, 299.27 and 300.07: Doctors take routine patients 39, 40, 41 and 42. Urgent patient 44 (joined 222.76) is waiting throughout, and is not seen until 307.08, an 84-minute wait.
  - The data also do not follow first-come-first-served: at 307.08 urgent patient 44 is seen ahead of routine patient 43, who joined the queue earlier (219.74).
  - I traced this by hand from one day. I did not count it across all 15 days, so the frequency is not established. The pattern is clear enough for the description to be changed, but not enough to say what the exact rule is.
- **Evidence the model follows the description rather than the data:** The model has the strict rule, so it cannot produce the routine-over-urgent starts seen above. Its routine waits are therefore longer than the data's in some periods and the order differs.
- **What the rule should be:** The collector should not write strict urgent priority. The data do not show strict urgent priority or strict first-come-first-served, and I could not find a simple rule that fits both. The collector should describe what the evidence supports, for example: the doctor queue is mostly served in arrival order, with urgent patients sometimes moved ahead of routine patients and sometimes not. The collector should record this decision in `conversation.md` under the decision maker's note, with the evidence above, or else tell the decision maker that the rule is unclear.

### 2. Waits and queues in the model are far too short in the peak

- **What the model does:** The round-2 model has almost no congestion. Its doctor waits and queues stay below the levels seen in the data.
- **What the real system does:** The real clinic has long peaks in the afternoon, e.g. day 13 (y1 of 60 to 94 minutes in periods 7 to 10, peaking at 93.5 in period 9) and day 10 (y1 of 40 to 61 minutes in periods 6 to 15). The round-2 results do not show this.
- **Evidence (counts over the periods, all periods shown in each file):**

  | Statistic | Data (15 days × 16 periods = 240) | Model round 2 (10 runs × 15 days × 16 = 2,400) |
  |---|---|---|
  | y1 ≥ 60 min | 6 (2.5%) | 0 (0%) |
  | y1 ≥ 30 min | 30 (12.5%) | 48 (2.0%) |
  | y3 > 0 (some patient waited over 30 min) | 23 (9.6%) | 12 (0.5%) |
  | y4 ≥ 5 (average doctor queue) | 31 (12.9%) | 64 (2.7%) |

  The model's proportion is far below the data's on every measure of congestion. With 240 data periods, a gap this large is not sampling noise.
- **Likely causes (not established):**
  - *Consultation times.* The model's consultation mean is about exp(2.190 + 0.509²/2) ≈ 10.2 minutes, with the same distribution for urgent and routine patients. The data's consultation durations (server 2 and 3 starts to departs) include some very long ones, e.g. patient 4 with Doctor 3 from 48.26 to 82.56 on day 13. I did not compute the data's consultation mean or spread, so I cannot say whether the fit is too short.
  - *Queues not carried across periods.* The code in `model/sim/` carries a state between periods, but the driver that does this is not in the folder, so I could not check that waiting patients and in-service patients are passed to the next period. If the driver resets the queues, waits would be understated, as seen here.
- **What the rule should be:** The collector should describe the consultation-time distribution and the period-to-period carry-over of waiting patients explicitly, and the builder should check them against the data: compute the data's consultation durations and compare their mean and spread with the lognormal fit, and confirm that a patient waiting at the end of one period is still in the doctor queue at the start of the next.

## What I checked

- **Triage-end fix (round 1, problem 1):** `simulator.py:207-212` now appends the patient to `doctor_q` with `q` set to the triage-end time. This is what I asked for in round 1, and the round-1 problem is resolved. Round 2 has 9,574 doctor starts (5,214 Doctor 2, 4,360 Doctor 3), and the outputs are no longer all NaN or zero.
- **Round-1 problem 2 (wait origin):** `q` is reset to the triage-end time (line 212), so the wait and the queue order now start at joining the doctor queue. Correct.
- **Arrivals:** 9,670 arrivals over 150 simulated days (64.5 per day), against 979 in the data over 15 days (65.3 per day). Urgent share: 2,742 of 9,670 (28.4%) against 278 of 979 (28.4%). Consistent.
- **Doctor starts vs. arrivals:** 9,574 doctor starts out of 9,664 nurse starts. Data: 961 doctor starts out of 979 arrivals (531 Doctor 2, 430 Doctor 3). Both leave about 1.5–2% of patients unseen by the end of the day, and the Doctor 2 share is similar (54.5% model vs. 55.2% data).
- **Dispatch order:** nurse, then Doctor 2, then Doctor 3, offered after each event (`_dispatch`, lines 128-146, called at line 224). Correct as described.
- **Output definitions:** y2 uses routine patients only (line 233), y3 uses waits strictly above 30 minutes (line 235), y4 is the time-average doctor queue (`area`, line 237). Correct.
- **Round-2 outputs file:** all 2,400 rows are present, with the run, day and period columns as specified.
- **Not checked:** the per-day driver (not in `model/sim/`), the lognormal fit values against the data, and the full count of priority violations across all days. `model/sim/fit.py` still reads `data/history.jsonl`, which is not in `data/`.

VERDICT: PROBLEMS FOUND
