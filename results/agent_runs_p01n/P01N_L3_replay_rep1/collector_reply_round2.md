Round 2 is written. The validation report showed two logic mismatches, and I changed the description to match the evidence.

**Changes to the description** (in `builder/CLAUDE.md`, System description section only; the rest of the file is byte-identical):
- **Capacity: 8 in the system, not 6.** The real system admitted customers at 6 and 7 in the system (210 and 162 decisions, the model balked both) and never admitted at 8 (0 of 114). Events day 1, period 4 confirm it: customers 6 and 7 are admitted, customer 8 balks.
- **Server 2 starts when at least 3 are waiting, not 5.** The real system started at 3 waiting (739 of 739) and 4 (153 of 153), and never at 2 or fewer. Event day 1, period 3 at t = 3.419 confirms it.

Both changes contradict the decision maker's document. The decision maker's note says to follow the evidence, so I did and recorded it in `conversation.md`; the decision maker can overrule it.

**Not changed:**
- Server 1, queue discipline, timing and bookkeeping: 0 mismatches.
- The service and arrival families. Part 2 fails in every configuration, but the report itself says those results are confounded by the logic errors. I'll re-judge them once the logic is clean. The service family is still the main doubt: the recorded service times do not fit an exponential.

**Files:** `spec/round2.md` (description, changes, open questions), `log.md` (round 2 entries with report lines and events), `conversation.md` (the decisions under the note).

DESCRIPTION READY: round 2