# Review of round 1

## Problems found

### 1. Patients never reach the doctors: the triage-end step drops them

- **What the model does.** In `model/sim/simulator.py`, when the triage nurse finishes (`run`, lines 207-211), the code clears server 1, and records a `depart` event for server 1. It never appends the patient to `doctor_q`. `doctor_q` is only ever written by the initial state (line 57). The only other reference is the dispatch loop for servers 2 and 3 (lines 137-146), which reads it. So after triage no patient is ever in the doctor queue, and no consultation ever starts.
- **What the real system does.** After triage the patient joins the doctor queue at the triage-end moment, and a doctor starts the consultation when one is free and the patient is the next by the urgent-first rule (`documents/user_prompt.md`, lines 6-7). In `data/events.csv` there are 1,907 `start`/`depart` rows for servers 2 and 3 over 15 days.
- **Evidence from the round-1 results.**
  - `model_results/round1/events.csv` (10 runs, 15 days): there are 19,576 server 1 `start`/`depart` rows and **zero** rows for server 2 or 3. Example, run 1, day 1: patient 1 arrives at 5.95, starts triage at 5.95, and ends triage at 8.73. There is no further event for patient 1. Patient 2's triage starts at 10.65 with no doctor event after it.
  - `model_results/round1/outputs.csv` (2,400 rows = 10 runs x 15 days x 16 periods): **every** row has y1 and y2 blank (no consultation started), every y3 is 0.0 and every y4 is 0.0. Real `data/outputs.csv` has y1 values from 0.07 to 93.5 minutes, y3 up to 1.0, and y4 up to about 13 patients waiting (for example day 13, period 9: y1 93.5, y3 1.0, y4 8.5; day 10, period 11: y1 61.3, y3 1.0, y4 13.1).
  - Arrival volume is not the cause. The model has 9,822 arrivals in 10 runs of 15 days, which is about 982 per 15 days. The real data has 979 arrivals in 15 days. So arrivals are roughly right, but the patients are lost after triage.
- **What the rule should be.** When a triage ends (`kind == 'triage_end'`), append the patient to `doctor_q` with `q = now` (the time it joins the doctor queue), keeping its `id`, `arr` and `cls`, before `_dispatch(now)` runs. Then the doctor dispatch order (urgent first, then longest waiting, by `q` then `id`) applies as written. The `outputs()` waits then start from the triage end, as the task requires.

### 2. The fit script cannot reproduce `params.json` from the data folder (traceability, not a cause of the round-1 results)

- `model/sim/fit.py` reads `data/history.jsonl` (line 19), with a list of arrivals and service times per day and period. `data/` does not contain that file. It contains only `events.csv` and `outputs.csv`.
- So `params.json` cannot be regenerated from the files the reviewer has. I could not check where its values came from. The parameters are plausible: summing the 16 per-period rates x 30 minutes gives about 65.3 patients per day, which matches the real 979 / 15 = 65.3; the triage median is about 2.9 minutes, and the real triage durations I spot-checked (for example 2.78, 3.31, 4.31, 2.05, 3.09 minutes) are in the same range.
- What the rule should be: either fit from `data/events.csv` (compute each patient's arrival, triage start/end, and consultation start/end, then fit the per-period arrival rates, `p_urgent` and the two lognormals), or provide the history file. The fit should be re-run and its output checked against the parameters in `params.json`.

## What I checked

- **Arrivals.** The model draws Poisson arrivals with one rate per 30-minute period (`_make_arrivals`, lines 157-171), using `arrival_rate[period]` per minute, and draws the class with `p_urgent` as a Bernoulli. This matches the description. Total volume matches the real data (see Problem 1).
- **Triage.** Server 1 serves the triage queue first come, first served (`_dispatch`, lines 130-134; key is `(q, id)`). Triage times are lognormal (`_draw_service`, lines 105-106, using `params['triage']`). This matches the description.
- **Doctor queue order.** Servers 2 and 3 take the doctor queue sorted by `(urgent first, then q, then id)` (lines 139-141). This matches the rule that urgent patients are always seen first and that the longest-waiting patient goes first within a class. The routine-only y2 uses the same wait list (lines 230-231). This is correct as written, but it is never exercised (Problem 1).
- **Dispatch order.** `_dispatch` offers the free staff in the order nurse, Doctor 2, Doctor 3 (lines 130-146). This matches.
- **Consultation times.** One lognormal is used for all consultations, for both classes (`_draw_service`, `self._dist(server)` returns `params['consult']` for servers 2 and 3, lines 94-95). This matches the description.
- **Simultaneous events.** Consultation ends are handled first, then triage ends, then arrivals (lines 21-24). This is a reasonable tie-break and does not conflict with the description.
- **Output definitions.** y1, y2, y3 and y4 are computed as the description says (`outputs()`, lines 226-235). These are correct as written, but y1-y4 are all empty or zero in the round-1 results because of Problem 1.
- **Round-1 results.** I checked the shape of all round-1 files. There are 10 runs x 15 days x 16 periods = 2,400 output rows, all with the right columns. The events file has the `run, day, time, event, id, server, cls` columns and only the server 1 rows carry patient flow.

Not checked: the lognormal parameters themselves against the real data (I could not run `fit.py`, and reading every triage and consultation duration by hand was not feasible; see Problem 2), and the per-period shape of arrivals in the model against the real data.

VERDICT: PROBLEMS FOUND
