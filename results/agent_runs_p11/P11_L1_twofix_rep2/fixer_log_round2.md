# Logic fixer log

## Round 1 correction

**Fault 1 (bookkeeping and C1): a patient who finished triage never joined the doctor queue.**
- Wrong: in `sim/simulator.py`, the triage-end branch of the main loop freed server 1 and dropped the patient. It was never added to the doctor queue, so no doctor could start it, and the queue lengths and `y4` were wrong from then on.
- Changed: the triage-end branch appends the patient to `doctor_q` with `q` = the time triage ended (no change to `description.md` needed; the description already said so).

**Fault 2 (C2): the doctor-queue order.**
- Wrong: the code took urgent patients first, then the longest-waiting patient. The recorded starts show that routine patients who have waited more than 30 minutes are taken together with the urgent ones (in order of joining the queue), and routine patients who have waited 30 minutes or less come after them. Testing the candidate rules on all 961 recorded doctor starts (`tmp/c2_rules.py`, `tmp/c2_variants.py`): the rule "urgent, or routine with wait > 30, first, then routine with wait ≤ 30, each by `q`" fits 961/961. The description's "urgent first" rule fits 141 of the 260 mixed-class decisions.
- Changed: `_dispatch` in `sim/simulator.py` uses the key `(0 if U or wait > WAIT_LIMIT else 1, q, id)`, computed at the moment of each start.
- Changed in `description.md`: the "Doctor queue" bullet in Logic, to the same rule in plain words. Nothing else in the description was changed.

**Not changed:** `sim/fit.py`, `sim/params.json`, the input models, the surrogates folder (no surrogate in this round).

**Last check (`python check_logic.py`, after both fixes):** steps 2892, steps with a mismatch 0. C1 start or wait 1934 checked / 0 mismatches; C2 which patient 1934 / 0; C3 which server 1934 / 0; timing 2892 / 0; state bookkeeping 2892 / 0. Errors: none.

Summary: two logic faults corrected (triage end did not join the doctor queue; doctor queue order ignored the 30-minute routine wait). Step replay has no mismatch on any part.
