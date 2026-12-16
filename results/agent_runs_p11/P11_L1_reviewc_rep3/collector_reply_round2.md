Round 2 is ready. The builder's `## System description` section now carries the corrected description, and I changed nothing else in its file.

The round 1 report (VERDICT: PROBLEMS FOUND) raised two problems. Both are about the builder's code, and the fixes are clarifications of the logic in `documents/user_prompt.md`, which I did not change:

1. **Patients never reach the doctors.** The description already said a patient joins the doctor queue when triage ends, but only in words. It now says this as an explicit step and as the only way into the doctor queue.
2. **Doctor wait measured from arrival.** One field `q` was used for both queues. It is now two fields: `arr` (arrival time, never changes) and `q` (time joined the current queue). `q` is reset to the triage-end time when the patient joins the doctor queue, and the doctor-queue ordering and `wait` use that `q`.

Nothing in the report pointed to a number, so I did not open `data/`. I also did not open the builder's code or the reviewer's evidence files; the report's evidence is taken as stated.

The decision maker was unavailable, so under `documents/decision_maker_note.md` I took these as clarifications. The three round 1 open questions (same-instant event order, triage variation by period or class, and remaining service rule) are still open and are carried into round 2. I have not asked the decision maker anything new.

**Files:**
- `spec/round2.md`: the description, changes from round 1, and open questions.
- `log.md` and `conversation.md`: round 2 entries, dated 2026-12-11.
- `tmp/splice_round2.py`: the script that wrote the section. It checked the heading and the `## Data` heading before writing.

**Checks:** the builder's section matches `spec/round2.md` exactly. The `## System description` and `## Data (days 1–15)` headings are in place. I did not keep a copy of the original builder file, so the "nothing else changed" check was done in memory before the write rather than by diffing against the original.

DESCRIPTION READY: round 2