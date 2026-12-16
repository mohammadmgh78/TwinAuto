Both logic faults are fixed. The step replay now reports 0 mismatches on every part, so the model agrees with the recorded events on all 2892 steps.

**Files read in this turn:** `CLAUDE.md` (from context), `report.md`, `description.md`, `sim/simulator.py`, `check_logic.py`, `log.md`, `check/report.md`, `check/mismatches.csv`, `data/events.csv` and `data/history.jsonl` (read by my scratch script). `check_logic.py` ran twice.

**What was wrong and what I changed**

1. **Triage end did not join the doctor queue.** In the triage-end branch of `sim/simulator.py`, the nurse was freed but the patient was dropped. It now joins the doctor queue at the moment triage ends, with `q` set to that time. This cleared the C1 and state-bookkeeping mismatches.

2. **Doctor queue order.** The code took urgent patients first, then the longest-waiting one. The recorded starts show a 30-minute rule. I tested the candidate rules against all 961 recorded doctor starts in `tmp/c2_rules.py` and `tmp/c2_variants.py`. The rule that fits every decision is: urgent patients, and routine patients who have waited more than 30 minutes, come first, in order of joining the queue. Routine patients who have waited 30 minutes or less come after them, also in order of joining. The wait is measured at the moment of each start. The "urgent first" rule fit only 141 of the 260 decisions where the classes differ. I implemented the new order in `_dispatch`, and rewrote only the "Doctor queue" bullet in `description.md` to match.

**Last check**

| Part | Checked | Mismatches |
|---|---|---|
| C1 start or wait | 1934 | 0 |
| C2 which patient | 1934 | 0 |
| C3 which server | 1934 | 0 |
| timing | 2892 | 0 |
| state bookkeeping | 2892 | 0 |

No errors. `fit.py`, `params.json`, the input models and the surrogates were left unchanged; no surrogate was needed this round. `log.md` has the full entry. I did not touch the validation team's `report.md`, which still shows the round-1 failure.