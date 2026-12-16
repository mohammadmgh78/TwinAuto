# Logic fixer log

## Round 1 correction

**What was wrong**
1. Triage end (`sim/simulator.py`, `run`): when server 1 finished a patient, the patient left server 1 but was never added to the doctor queue. Patients vanished from the doctor queue, which caused most C1 mismatches and all state-bookkeeping mismatches. Fixed: the patient joins the doctor queue at the triage-end time with `q` = that time.
2. Doctor dispatch order (`sim/simulator.py`, `_dispatch` / `_doctor_key`): the description ranked all urgent patients before all routine ones. The recorded starts (961 doctor starts, days 1–15) disagree with that. Real doctors take a routine patient who has waited 30 minutes or more ahead of urgent patients. Test on the recorded decisions: this rule chooses the patient the real doctor took in 961 of 961 cases; strict urgent-first chose it in 842 of 961; pure FIFO in 884 of 961. The 30-minute boundary (≥ vs >) is not decided by the data (no wait lies exactly on 30).

**What changed**
- `sim/simulator.py`: `triage_end` appends the patient to `doctor_q` with `q = now`. New constant `OLD_WAIT = 30.0`. New `_doctor_key`: group 0 = waited ≥ `OLD_WAIT`, group 1 = urgent, group 2 = routine; within each group, earliest `q` first, then id. Used by servers 2 and 3.
- `description.md`: the Doctor queue rule now states the 30-minute group first, then urgent, then routine, each by `q`. No other part was changed; the input models, headings and "Changes from the previous version" are untouched.
- `sim/fit.py`, `sim/params.json`, `surrogates/`: not changed.

**Last check (`python check_logic.py`)**
- Steps: 2892; steps with a mismatch: 0
- C1 start or wait: 1934 checked, 0 mismatches
- C2 which patient: 1934 checked, 0 mismatches
- C3 which server: 1934 checked, 0 mismatches
- Timing: 2892 checked, 0 mismatches
- State bookkeeping: 2892 checked, 0 mismatches
- Errors: none
