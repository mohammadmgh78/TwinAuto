Round 5 is written. The round-4 report found two problems, and I changed the description for both. I could not confirm the cause of the first.

**Problem 1 (Standard-first share in the 2–5 minute band): changed, cause not confirmed.**
- The round-4 model serves Standard first 42% of the time, with 99% after a Standard decision and 26% after a Premium one. The data give about 0.87 and 0.67 with my definition, and about 79% overall.
- I cannot see the builder's code, so I cannot say whether its fit or its state tracking differs from the description. I rewrote the description to remove ambiguity instead:
  - what counts as a queue customer and as a band decision;
  - that every queue start, including forced ones, updates the previous-customer state;
  - an explicit fitting recipe for each probability.
- The report's figures (95.6% and 67.5%) do not match my counts (0.868 and 0.673 for the previous queue customer; 0.865 and 0.549 for the previous band decision). I used my numbers and noted the difference.

**Problem 2 (Premium waits too long early in the day): changed, on thin evidence.**
- This problem has now appeared in two reports. Band decisions in periods 0–2 were Standard-first in only 4 of 13 cases, against 352 of 441 later.
- I added a separate probability `p_E` for periods 0–2 and kept `p_S`/`p_P` for later periods. The cut at period 3 was chosen after looking at the data, so the split is post-hoc. If the early-day problem persists, the split is probably not the cause.

**Files:**
- `spec/round5.md`: the description, changes, and open questions.
- `log.md`: each change with its data check.
- `conversation.md`: the decisions taken under the note, plus one question for the decision maker about the first 90 minutes.

DESCRIPTION READY: round 5