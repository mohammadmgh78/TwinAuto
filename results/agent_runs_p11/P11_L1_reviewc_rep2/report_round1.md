# Review of round 1

## Problems found

### 1. Patients never join the doctor queue after triage, so no patient is ever seen by a doctor

- **What the model does.** In `model/sim/simulator.py`, the `triage_end` branch of the main loop (lines 207–211) removes the patient from the triage nurse (`self.srv[0] = None`) and records a `depart` event at server 1. It never adds the patient to `self.doctor_q`. The only other place the doctor queue is touched is the dispatch at lines 138–146, which reads it. Nothing in `simulator.py` appends to `doctor_q` (grep for `doctor_q` returns only lines 57, 112, 138–139, 248). So the doctor queue stays empty, and servers 2 and 3 are never offered a patient.
- **What the real system does.** After triage ends, the patient joins the doctor queue at that moment, with the queue time set to the triage end time and the urgency kept. Doctors then start patients from that queue. In the real data there are 961 doctor starts (server 2 or 3) across 979 arrivals over 15 days, and waits are often long: for example, day 13 period 8 has y1 = 73.8 min and y3 = 1.0, and day 13 period 9 has y1 = 93.5 min and y4 = 8.5.
- **Evidence from the round-1 results.**
  - `model_results/round1/events.csv`, 10 runs × 15 days: 9,767 triage completions (`depart` at server 1), and **0** `start` or `depart` events at server 2 or 3. The patients in the log are triaged and then vanish. Example, run 1 day 1: patient 1 starts triage at 5.95 min and departs triage at 8.73 min, with no later event for that patient; patient 2 departs triage at 14.81 min, with no later event.
  - `model_results/round1/outputs.csv`: all 2,400 rows (10 runs × 15 days × 16 periods) have y1, y2 and y3 empty, and y4 = 0.0. So every output is NaN or zero, against real y1 values up to 93.5 min and real y4 values up to 13.3.
  - The arrivals are generated, but no patient ever reaches a doctor, so the arrivals, the urgent/routine split and the queue never affect the outputs.
- **What the rule should be.** When a triage ends, the patient must join the doctor queue at that moment: append `{'id': p['id'], 'arr': p['arr'], 'q': now, 'cls': p['cls']}` to `self.doctor_q` (with `q` = the triage end time, which is the time the doctor wait starts), and then call dispatch as the loop already does. The queue key used by dispatch (urgent first, then `q`, then `id`) is already correct once patients are in the queue. The same fix is needed wherever the triage-end patient is carried into `state_out` for the next period (it must be in `doctor_queue` when the period ends, not lost).

## What I checked

- **Documents vs. code, dispatch order.** `_dispatch` (lines 128–146) offers the nurse first, then Doctor 2, then Doctor 3, and the nurse's queue is first come, first served (key `(q, id)`). This matches `documents/user_prompt.md`.
- **Doctor priority, by reading only.** The doctor queue key (`0 if cls == 'U' else 1`, then `q`, then `id`) gives urgent patients priority and, within an urgency class, the longest-waiting patient first. This matches the document. I could not check it against the data, because problem 1 means the code path is never exercised in the round-1 results.
- **Consultation distribution.** A single lognormal (`params['consult']`) is used for all consultations, regardless of urgency (`_dist`, line 95). This matches the document.
- **Triage distribution.** Lognormal (`params['triage']`), as the document says.
- **Arrival process.** Arrivals are Poisson with a separate rate for each 30-minute period (`params['arrival_rate'][period]`, exponential inter-arrival times, lines 157–165). The rates are per minute and the periods are 16 in number, as in the data. Totals match: 979 real arrivals over 15 days (65.3 per day) against 9,822 model arrivals over 150 day-runs (65.5 per day). I did not check the per-period counts.
- **Urgent share.** Real: 278 of 979 arrivals are urgent (28.4%). Model: 2,722 of 9,822 (27.7%). `p_urgent` = 0.284 in `params.json` is consistent with the data.
- **Output definitions.** `outputs()` (lines 226–235) computes y1 as the mean wait of doctor starts, y2 the mean wait of routine doctor starts, y3 the share with wait > 30 min, and y4 the time-average doctor-queue length over the period, all as defined in `CLAUDE.md`. The definitions are correct, but they give NaN/0 here because of problem 1.
- **Not checked.** Triage durations and consultation durations in the model's event log against the real data (the model has no doctor events to compare with, and I did not compare the triage durations separately). Per-period arrival counts. Multi-period state carry-over (`state_out`) beyond reading it. These are open until the model produces doctor events.

VERDICT: PROBLEMS FOUND
