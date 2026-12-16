Round 4 is written, but only problem 1 of the round-3 report led to a change. Problem 2 (Premium customers waiting too long early in the day) is still open.

**Problem 1 (serial dependence in the 2–5 minute band): changed.**
- The Standard-first probability now has two values, `p_S` and `p_P`. The builder picks one by the type of the most recent queue customer earlier that day: a customer who started service after waiting.
- My data check gives 0.868 Standard-first after a Standard queue customer (n=258) and 0.673 after a Premium one (n=196). The report's figures (95.6% and 67.5%) were not reproduced by my count.
- I used the previous queue customer rather than the previous band decision the report suggested. The band-based split is stronger (0.865 vs 0.549), but the builder cannot read it from `today` without rebuilding the queue.
- The cause of the dependence is still unknown. Checks on cumulative history and time of day gave no clean rule.

**Problem 2 (early-day Premium waits): not changed.**
- The data hint at a cause: in periods 0–2, Standard was taken first in 4 of 13 band decisions, against 352 of 441 later. That would make Premium customers wait less early in the day, which matches the report.
- But 13 decisions is too few to justify a period rule. Premium waits are also high in period 2 (48%), so the pattern is not one-sided.
- This departs from the rule that every report problem should lead to a description change. I left it open rather than guess. Adding a period rule is a decision for the decision maker.

**Files:**
- `spec/round4.md`: the description, changes, and open questions.
- `log.md`: each change with its data check.
- `conversation.md`: the decisions taken under the note, plus one question for the decision maker.

DESCRIPTION READY: round 4