Stage 1 passes on this check. The step replay now has no mismatch in any part (C1, C2, C3, timing, state bookkeeping, errors), so the 95% threshold is cleared with no decision mismatches left.

Files read since my last message: `log.md` (existing file, appended to).

**What was wrong and what I changed (`sim/simulator.py`, `description.md`):**

1. **Triage end did not feed the doctor queue.** When server 1 finished a patient, the patient left the nurse but was never added to the doctor queue. A triage end now puts the patient in the doctor queue with `q` set to that time. This was behind the C1 and state-bookkeeping mismatches.
2. **Doctor queue order was wrong.** The model always took urgent patients before routine ones. The recorded starts show that a patient who has waited more than 30 minutes is taken first, whatever its class, longest wait first. Otherwise urgent comes first, then routine, longest wait first within a class. On the 260 recorded doctor decisions where both classes were waiting, this rule matches all 260. A 29- or 31-minute cutoff matches fewer, and strict urgent-first matched 141.

**Last check (`python check_logic.py`):**

| Component | Checked | Mismatches |
|---|---|---|
| C1 start or wait | 1934 | 0 |
| C2 which patient | 1934 | 0 |
| C3 which server | 1934 | 0 |
| timing | 2892 steps | 0 |
| state bookkeeping | 2892 steps | 0 |

There were no errors. I ran the check twice, once after each fix. No surrogate is named in the description, so none was used.

**Choices I made:**
- The doctor rule uses a strict "more than 30 minutes" cutoff, matching the `WAIT_LIMIT` already in the code and the y3 definition.
- I left `sim/fit.py`, `sim/params.json` and the input-model sections of `description.md` untouched. The "Changes from the previous version" subsection also stays as it was.

`log.md` has the full write-up and counts. Scratch analysis is in `tmp/`.