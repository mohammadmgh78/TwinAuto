Round 2 is written into the builder's System description. The two problems in the round-1 report are fixed.

**What changed**
- **Server 2 threshold:** it now starts a customer when at least **3** are waiting, down from 5. The count includes a customer who has just joined and is taken after Server 1 has taken its customer at that instant.
- **Server 2 pick:** it takes the customer at the **front** of the queue, the one who has waited longest. Both servers now take from the front, so the queue is first-in-first-out.

Nothing else in the logic or the input models changed.

**Why I accepted the report's change**
The documents say threshold 5 and back of queue. The report's evidence contradicts both, and the decision maker's note says to follow the data in that case. I checked the one event the report cites: day 1, period 3, t = 3.419. Customer 4 joins, leaving three waiting, and customer 2 (the longest-waiting) starts on Server 2. That matches the new rule. I did not re-derive the report's other counts, since the collector rules forbid reconstructing the logic from the event log.

**Verification**
- The builder file differs from its pre-round-2 backup only in the two Server 2 lines. Headings and everything outside the section are identical.
- `spec/round2.md` holds the description exactly as written, with the changes listed.
- The decisions are logged in `log.md` (items 12 and 13) and in `conversation.md`, both recorded as taken under the note.

**Still open:** Q1 from round 1, about customers left in the system at the end of period 15. The decision maker has not been asked, and the current choice is to drop them.

**Note:** `log.md` changed on disk while I was working. I took its current state as given. My round-2 entries are present at the end of the file.

DESCRIPTION READY: round 2