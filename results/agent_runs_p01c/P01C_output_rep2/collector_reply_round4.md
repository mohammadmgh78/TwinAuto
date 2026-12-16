For round 4 I lowered Server 2's threshold again: it now starts a customer when **at least 3** are waiting, instead of 4. Nothing else changed. I took this decision under your note and recorded it in `conversation.md`.

**Why:** the round 3 report confirms that Server 2's threshold is the rule that matters. Moving it from 5 to 4 brought both outputs closer to the real desk, but all tests are still rejected:

| Output | Distance from correct (W), round 1 → 3 | Mean PIT, round 1 → 3 |
|---|---|---|
| Server 2 busy fraction (`y2`) | 0.150 → 0.076 | 0.65 → 0.58 |
| Time in system (`y1`) | 0.200 → 0.143 | 0.30 → 0.36 |

The model still has Server 2 too idle and customers in the system too long, and logic still carries about 83% of the error. So I took one more step the same way.

**How sure I am:** fairly sure the real value is 3 or lower, since the round 3 errors are about half of round 1's. If the next report shows the error reversed, the true rule lies between 3 and 4 or has a different form. If it is still too idle, I'll try 2. There is still no step replay (Part 1) to confirm the rule directly or rule out a mistake in the builder's code.

**Also noted:** service times now carry 17% of the error in time in system, up from 7%. I'll look at the service model once the logic passes.

I checked the builder's file: only the three threshold lines changed. The record is in `spec/round4.md`, `log.md` and `conversation.md`.

DESCRIPTION READY: round 4