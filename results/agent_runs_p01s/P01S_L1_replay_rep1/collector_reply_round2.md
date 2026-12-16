Round 2 is written. The validation report showed one logic error, and I changed only that.

**Change:** Server 2 now starts a customer when it is idle and at least **3** customers are waiting. The documents said 5.

**Evidence:** in `from_test/round1.md`, 892 of 6,425 Server 2 decisions mismatched. All of them were at 3 or 4 waiting, where the real system started a customer and the model did not. The real system never started with 0–2 waiting, and both agreed at 5 and 6. I checked the three cited events in `events.csv` (day 1, period 3). Each start happens once the queue holds 3 waiting customers. The note says to follow clear evidence over the documents, so I did, and I recorded it in `conversation.md`.

**Unchanged:**
- Server 1, admission and balking, queue discipline, timing and bookkeeping had 0 mismatches, so they stay as they are.
- The arrival and service input families stay as they are. Part 2 fails every configuration, but the importance shares put 0.88–0.93 of the variation on Logic. That is the logic error, so the report does not yet show an input-model problem. I'll re-test once the logic matches.

**Builder file:** I checked the builder's `## System description` after the edit. The only line that differs from the round-1 version is the Server 2 threshold line. The section body matches `spec/round2.md`.

**Open questions** (in `spec/round2.md`, not yet tested):
1. Same-instant order: when Server 1 finishes with 3 waiting, it takes one first, so Server 2 sees 2 and does not start. If Server 2 checks first, it starts. This now matters, and the next report may show it.
2. Whether the limit of 8 includes customers being served (assumed yes; round 1 showed no admission mismatches).
3. Whether arrival rates are constant within each half-hour.

DESCRIPTION READY: round 2