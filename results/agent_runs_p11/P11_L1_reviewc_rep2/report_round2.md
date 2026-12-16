# Review of round 2

## Problems found

None

The round-1 problem (patients never joining the doctor queue after triage) is fixed. The triage-end branch of `model/sim/simulator.py` (lines 207–215) now appends the patient to `self.doctor_q` with `q` = the triage-end time, keeps `cls`, and only then frees the nurse. Doctors now start patients: 9,574 doctor starts across 10 runs × 15 days (about 64 per day), against 961 real doctor starts over 15 days (about 64 per day).

## What I checked

- **Round-1 problem is fixed.** `model_results/round2/events.csv` has 9,574 `start` events at server 2 or 3 (4,360 for server 3 and 5,214 for server 2). `model_results/round2/outputs.csv` has 2,350 of 2,400 rows with a non-empty y1, against none in round 1.
- **Queue and dispatch logic (by reading).**
  - Triage is first come, first served, by `(q, id)` (line 131).
  - Doctors take urgent patients first, then the longest-waiting, by `(urgent first, q, id)` (lines 139–140). This matches the document.
  - Dispatch offers the nurse, then Doctor 2, then Doctor 3 (lines 128–146). This matches the document.
  - Patients join the doctor queue at triage end with `q` = triage end (lines 209–211), so waits are measured from the right time.
  - The y1–y4 definitions in `outputs()` match `CLAUDE.md`.
- **Consultation and triage distributions.** One lognormal is used for all consultations, for urgent and routine alike (`_dist`, line 95), and triage uses its own lognormal. This matches the document. I hand-checked durations from `data/events.csv` for patients 1–8 on day 1: triage durations 2.1–4.3 min and consultations 7–17 min, which fit the fitted medians (about 2.9 and 8.9 min). This is a small sample, not a statistical test of the fit.
- **Arrival rates per period (counts in `events.csv`, real vs model per run).**
  - Period 0 (0–30 min): real 39 arrivals in 15 days, expected from `params.json` 39; model 39.3.
  - Period 3 (90–120 min): real 83, expected 83; model 82.9.
  - Period 5 (150–180 min): real 83, expected 83; model 89.1.
  - Period 7 (210–240 min): real 50, expected 50; model 44.9 (about 2 standard errors low for 10 runs; I do not count this as a problem).
  - Period 13 (390–420 min): real 48, expected 48; model 44.7.
  - Totals: real 979 arrivals (65.3 per day); model 9,670 over 150 day-runs (64.5 per day).
- **Urgent share.** Real 278 of 979 (28.4%); model 2,742 of 9,670 (28.4%). `p_urgent` in `params.json` (0.2840) matches the real data.
- **Output scale.** Model y1 values are on the same scale as the real ones (for example, real day 13 periods 4–9 have y1 from 23 to 94 min; model day 9 period 10–12 has y1 from 8.8 to 21.8). Model and real waits both show the afternoon peaks.
- **Not checked, and so not passed on them.**
  - **Per-period output comparison.** I looked at model run-level values but did not average the 150 model values per period against the 15 real days, so I have no statistic for period-by-period agreement.
  - **Priority rule in the event log.** I could not confirm from the event log that routine patients are never started while an urgent patient waits, because the log does not record class on `start` events and grep cannot join ids across rows. The rule holds in the code (above).
  - **Service-time distributions across all records.** I did not compare the full sample of triage or consultation durations with the fitted lognormals; the check above is a hand-check of 8 patients.
  - **`fit.py`.** It reads `history.jsonl`, which is not in `data/`, so I cannot reproduce `params.json` from the files here. The arrival rates and `p_urgent` in `params.json` do match the data in `data/events.csv`, so they were evidently fitted from the same records, but the fitting script itself is not traceable from this folder.

VERDICT: NO PROBLEM FOUND
