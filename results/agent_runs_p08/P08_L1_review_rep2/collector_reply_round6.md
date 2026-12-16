Round 6 is written, but it does not fix the problem that has now come back in rounds 4 and 5, and I could not find the cause from the collector side.

**What the round-5 report says:** after a Premium-first decision in the 2–5 minute band, the model serves Standard first 25% of the time. The real share is about 68%, and the model's overall band share is 41% against 79% in the data. This is the same problem as in round 4, and the description has been changed twice for it without effect.

**What I checked:** I recounted the data from `history.jsonl`, independently of the earlier event-log analysis:
- after a Standard queue customer that day: 0.865 (n=259);
- after a Premium queue customer: 0.677 (n=195);
- periods 0–2: 0.31 (n=13).

These match the counts I used for round 5, so the description's numbers are right. The model's 25% does not follow from the description as I wrote it.

**What I changed:** only wording. I made clear that `p_E`, `p_S` and `p_P` are conditional fractions for their own groups, not the overall Standard-first share. I also added a worked example of how the previous-customer state is tracked. I did not change any number, because the description gives families and the builder fits the values.

**What I could not check:** I cannot see the builder's code or fitted values, so the cause is not confirmed. It could be the fitting code, the state tracking, or a misreading of the description. A check by someone with access to the builder folder would settle it: compare the fitted `p_E`, `p_S`, `p_P` with the counts above.

**Also still open:** the early-day Premium waits in period 1 persist in the model even with the period 0–2 probability in place. So the band probabilities alone do not explain that problem.

**Files:**
- `spec/round6.md`: the description, changes, and open questions.
- `log.md`: the round-6 entry with the data checks.
- `conversation.md`: the decisions taken under the note, plus a question for the decision maker about checking the builder's fitted values.

DESCRIPTION READY: round 6