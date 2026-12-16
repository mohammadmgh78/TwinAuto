Round 2 is ready. The round 1 report found one problem, so I changed the description.

**What the report says:** after triage, no patient joins the doctor queue, so no doctor ever starts a consultation. The round 1 build has 9,767 triage completions and 0 doctor events, and every output is NaN or 0.

**What I changed in the builder's System description:**
- **Triage end (Events item 2):** the logic is the same as in round 1, but it is now two explicit steps. At the triage-end time the patient joins the doctor queue with `q` = that time, and only then does server 1 become free. The round 1 wording already said this. The builder's code missed it, so the gap was in the build, not in the spec.
- **Simulation window:** every patient still waiting at `t_stop` is returned in the state, in either queue. That includes patients whose triage ended in the window. The report pointed to this when it said the patient "must be in `doctor_queue` when the period ends, not lost."

Nothing else changed. I checked the builder's file against `spec/round1.md`, and the only differences are in those three places. I did not open the data, because the problem is a code path that never ran, so the data adds nothing to it. The round 1 open questions (same-instant ties, triage variation, remaining-service rule) are still open. The report did not raise them.

**Files:**
- Builder's `CLAUDE.md`: only the System description section changed. The Changes section says what changed, with no code instructions.
- `spec/round2.md`: a copy of the description, the changes and the open questions.
- `log.md` and `conversation.md`: the round 2 entries. The decision was taken under `decision_maker_note.md`, and the decision maker should confirm it when available.

DESCRIPTION READY: round 2