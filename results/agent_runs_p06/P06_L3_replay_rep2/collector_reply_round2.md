Round 2 is written. The builder's System description matches `spec/round2.md`, and the file changed only in the rule lines I replaced. The report had two clear rule errors and one that I read as a consequence of the first.

**What the report showed (round 1, Part 1)**
- **Premium choice (C3, 385 mismatches):** the real system took the longest-waiting Premium customer in all 1838 Premium starts. The documents say "called most recently". The report contradicts that, so I changed the rule to first-come-first-served among Premium customers.
- **Standard vs Premium choice (C2, 257 mismatches):** the real system takes a Standard customer below 5 minutes when several Standard customers are waiting. The threshold falls as the number of Standard customers waiting rises. The cells in the report's table fit a threshold of 5.0 − 0.5 × n, where n is the number of Standard customers waiting, counting the longest-waiting one. That gives 4.5, 4.0, 3.5, 3.0, 2.5 and 2.0 minutes for n = 1 to 6. I checked two cited events in `events.csv`, and both match the formula.
- **Clean:** agent choice (C1, C5), Standard order (C4), timing and bookkeeping had no mismatches.

**Input models: unchanged.** Part 2 of the report mixes logic and input errors while Part 1 has mismatches, and the report itself says to fix the logic first. Exponential service remains open: the data still disagree with it, and the documents still name it.

**Decision taken under the decision maker's note.** The Standard threshold and the Premium order both overrule the documents. I recorded them in `conversation.md` as taken under the note, with the evidence. The decision maker should review both when they return.

**Open points**
- The 0.5 × n form is supported for n up to 6. For 7 or more Standard customers waiting, the report has few decisions, so the form is not tested there. The next report should show whether it holds.
- The Premium count is not part of the new rule. The report's best predictor pair did not include it, but I could not test that directly.

**Files**
- `collector/spec/round2.md`: description, changes and open questions.
- `collector/log.md`: round 2 decisions 11–14 with their sources.
- `collector/conversation.md`: round 2 decisions, taken under the note.

The next step is round 3, after the builder rebuilds and the validation team reports again.