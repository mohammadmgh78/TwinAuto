Round 2 is prepared and the builder's System description is updated. The report found problems, so this is not a NO CHANGE round.

**What changed in the System description** (verified: only lines inside the `## System description` section differ in the builder's `CLAUDE.md`, and the headings are intact):

1. **Agent 3 and the back office (report problem 2).** The data does not support "back office at once". Agent 3 takes an arrival to an empty queue, with Agents 1 and 2 busy, only if less than 10 minutes have passed since its last call ended. Every taken case had a gap of at most 9.45 min, and every refused case had a gap of at least 10.03 min. The description now has Agent 3 stay on the phones for a 10-minute window after each call, and dispatch step 3 lets it take the one waiting caller inside that window. The value 10 is a round number inside the gap.
2. **Arrival rate (report problem 3).** One constant rate is replaced by 16 Poisson rates, one per half-hour period, fitted per period. Arrivals per period over 15 days range from 150 to 365, i.e. 0.33 to 0.81 calls per minute, against the single rate of 0.55.
3. **Wait measured from arrival (report problem 1).** The rule was already in the description. It is now stated explicitly: the queue-joining time is set once at arrival and never reset. The bug is in the builder's code, so the rebuild should fix it.

**Decisions taken under `decision_maker_note.md`** are recorded in `conversation.md`, with the evidence, for the decision maker to confirm or overrule. Two items are open:
- Is 10 minutes right? The data only places the boundary between 9.45 and 10.03 minutes.
- Should a caller who arrives to a queue of 2 or 3 while Agent 3 is inside its window be taken by Agent 3? The data has no such starts. I did not count the refusals, because I used my three analysis scripts for this round. The description currently takes only the one-caller case.

**Files:** `spec/round2.md` (the description with changes and open questions), `log.md` (round 2 table with report line references), `conversation.md` (the decisions), and `tmp/` (the three analysis scripts and the splice script). I did not open anything else in the builder's folder.

DESCRIPTION READY: round 2