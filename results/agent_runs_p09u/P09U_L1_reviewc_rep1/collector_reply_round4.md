Round 4 is written. The report found problems, so this is not a NO CHANGE round.

**What I found:**
- **My round 3 change did nothing.** The reviewer is right. While Agent 3 is free inside its window, the queue is always empty, so the round 2 and round 3 conditions never differ. I checked this against the real log: no start on Agent 3 ever happens with 2 or 3 waiting outside the depart rule. Round 3 had no effect on the model, which explains why its output matched round 2 exactly.
- **A likely cause for part of the excess.** Carry-over across period boundaries was never checked. If the model resets the window at each period start, it would take 131 real refused lone arrivals over 15 days. The reviewer's arrival-direct excess is 132. That is a candidate, not a confirmed cause.
- **The rest is unexplained.** About 185 Agent 3 starts per run remain unexplained by this candidate.

**What changed in the System description:** the window is measured from the day-clock time of Agent 3's most recent call end. A period start or `t_start` does not reset it. Times in `today['completions']` are relative to the current period and may be negative, so they must be compared on that scale. Nothing else changed, and I did not change the rule itself.

**Verification:** the builder's section matches the round 4 text, and the only other differences are the expected changes in the round 2 and 3 sections (no other lines changed). In the process I ran the round 3 splice by mistake and then ran round 4 over it. The end state is correct, and I verified it.

**Rejected options:** not re-opening the window after each call (the real log has a chained take), and a shorter length (the real decisions need a length between 9.45 and 10.03 min).

**For the decision maker** (recorded in `conversation.md`, decided under the note): whether the strict "less than 10 minutes" is right, and whether Agent 3 should take a caller who arrives to a queue of 2 or 3 inside its window. Neither is confirmed by the real log.

Files: `spec/round4.md`, `log.md`, `conversation.md`, and `tmp/period_reset_check.py`.

DESCRIPTION READY: round 4