# Logic fixer log

## Round 1 correction

**What was wrong**
1. Triage end (`sim/simulator.py`, `run`): when server 1 finished a patient, the patient left server 1 but was never added to the doctor queue. Fixed: the patient joins the doctor queue at the triage-end time (`q` = now). This caused the C1 mismatches (doctors not starting patients who were waiting) and the state-bookkeeping mismatches (patients missing from `doctor_queue`).
2. Doctor queue order (`sim/simulator.py`, `_dispatch` / `_doctor_key`): the model always took urgent patients before routine ones. The recorded starts show that a patient who has waited more than 30 minutes is taken first, whatever its class (longest wait first). Otherwise urgent first, then routine, longest wait first within a class. Checked on the 260 recorded doctor decisions where both classes were waiting: this rule matches all 260; a threshold of 29 or 31 minutes matches fewer (259, 257); the strict-priority rule matches 141 of 260 (the remaining 119 mismatches).

**Changes**
- `sim/simulator.py`: (1) the patient joins the doctor queue at the end of triage; (2) doctor selection by the rule in `_doctor_key` (wait > 30 min first, longest wait; then U, then R; longest wait within a class).
- `description.md`: the doctor-queue ordering bullet rewritten to state the rule above. No other part changed (input models, headings and "Changes from the previous version" untouched).
- `sim/fit.py`, `sim/params.json`, surrogates: not changed (no surrogate is named in the description).

**Counts of the last check** (`python check_logic.py`)
| Component | Checked | Mismatches |
|---|---|---|
| C1 start or wait | 1934 | 0 |
| C2 which patient | 1934 | 0 |
| C3 which server | 1934 | 0 |
| timing | 2892 (steps) | 0 |
| state bookkeeping | 2892 (steps) | 0 |

Steps with a mismatch: 0 of 2892. Errors: none.

**Summary:** triage ends now join the doctor queue, and doctors take patients who have waited more than 30 minutes first (any class, longest wait first), otherwise urgent before routine. The step replay has no mismatch in any part. Checks run: 2 (the first after the triage fix, the second after the doctor-rule fix; the second is the last).
