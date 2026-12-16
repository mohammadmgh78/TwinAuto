# Review of round 1

## Problems found

### 1. Patients never reach the doctors (the doctor queue is never filled)

- **What the model does:** In `_Clinic.run`, when a triage ends (`kind == 'triage_end'`, `model/sim/simulator.py:207-211`), the code frees the nurse and writes a `depart` event for server 1, but it never appends the patient to `self.doctor_q`. The only other place that touches `doctor_q` is the pop in `_dispatch` (line 139). So no patient ever enters the doctor queue after arrival, and neither doctor is ever started on a patient who came in during the simulation.
- **What the real system does:** When triage ends, the patient joins the doctor queue at that moment, and the doctors serve them (`documents/user_prompt.md`, rule 3; `data/events.csv` has 531 `start` events for server 2 and a similar number for server 3).
- **Evidence:**
  - `model_results/round1/events.csv`: the nurse has 9,809 `start` events over 10 runs × 15 days, but there are **zero** `start` or `depart` events for servers 2 or 3 in any run or day.
  - `model_results/round1/outputs.csv`: all 2,400 rows (10 runs × 15 days × 16 periods) have y1, y2 and y3 empty (NaN) and y4 = 0.0. The model never has a patient waiting for a doctor.
  - `data/outputs.csv` for comparison: day 13, period 9: y1 = 93.5 min, y3 = 1.0; day 10, period 10: y1 = 60.4 min, y3 = 1.0; day 7, period 6: y1 = 26.5 min, y4 = 6.4. Doctor waits and queues are large in the real clinic.
- **What the rule should be:** At the end of a triage (time `t`), move the patient to the doctor queue, with the queue entry time set to `t`, and then offer the doctors work in the order Doctor 2, Doctor 3 (the existing `_dispatch` does this once the patient is in the queue). Routine patients wait only while no urgent patient is in the doctor queue, and among equal urgency the earliest queue entry is seen first.

### 2. The wait for a doctor is measured from the arrival time, not from the moment the patient joins the doctor queue

- **What the model does:** A patient's record is created on arrival with `q = arrival time` (line 215). `_begin` copies it unchanged into the server slot, and the doctor dispatch uses `q` for both the ordering (line 140, `x['q']`) and the wait (line 141, `wait = now - p['q']`). Nothing resets `q` when triage ends.
- **What the real system does:** The wait for a doctor runs "from joining the doctor queue to the start of the consultation" (`data/outputs.csv` definition of y1), and the patient who has waited longest *for a doctor* is seen first. Triage time must not count toward that wait, and the doctor-queue order must follow the triage-end time.
- **Evidence:** Code only. This is latent: it has no effect in round 1 because of problem 1, but any fix to problem 1 that only appends the patient to `doctor_q` would keep this error, which would inflate y1, y2 and y3 by the triage time and reorder the doctor queue by arrival time.
- **What the rule should be:** When the patient is appended to the doctor queue at triage end, set their `q` to that triage-end time. The ordering key and the wait then use the time the patient joined the doctor queue.

## What I checked

- **Arrivals:** `model/sim/params.json` has one rate per 30-minute period (16 values, sum 2.18 per minute, about 65 patients per day). The model's round-1 results have 9,822 arrivals over 150 simulated days (about 65.5 per day). The real `data/events.csv` has 979 arrivals over 15 days (about 65.3 per day). Per-period rates were not checked one by one.
- **Urgent share:** `p_urgent` = 0.284 in `params.json`. Model results: 2,722 urgent of 9,822 arrivals (27.7%). Data: 278 of 979 (28.4%). Consistent.
- **Triage:** triage uses the lognormal `params['triage']` (`simulator.py:95`), and the nurse serves first come, first served (line 131). The round-1 nurse starts (9,809) are consistent with the arrivals. The triage parameters themselves were not checked against the data.
- **Dispatch order:** `_dispatch` runs nurse, then Doctor 2, then Doctor 3 (lines 128-146), and it runs after every event (line 221). This matches the rule. The triage-end branch runs before dispatch, so once problem 1 is fixed the doctors will be offered the patient in the right order.
- **Doctor priority:** urgent patients first, then longest waiting for a doctor, is coded as `(0 if U else 1, q, id)` (line 140). This is correct as written, but see problem 2 for what `q` means.
- **Consultation times:** one lognormal (`params['consult']`) is used for both doctors and for both urgent and routine patients (line 95, lines 105-106). Correct. The parameters were not checked against the data.
- **Interruptions and limits:** no interruption, no balking and no queue limit in the code. Correct.
- **Outputs:** y3 counts waits strictly above 30 minutes (line 232), y2 uses routine patients only (line 230), y4 is the time-average doctor-queue length (`area` integral, lines 112 and 234). These definitions match `data/outputs.csv` as described.
- **Not checked:**
  - The per-day driver that carries the state from one 30-minute period to the next is not in `model/sim/`, so I could not check how periods are chained or how the day starts.
  - `model/sim/fit.py` reads `data/history.jsonl`, but `data/` only has `events.csv` and `outputs.csv`. I could not reproduce `params.json` from this folder; I could only check its arrival and urgent-share values against `data/events.csv` by counting rows.
  - The lognormal `mu` and `sigma` values were not verified against the data.

VERDICT: PROBLEMS FOUND
