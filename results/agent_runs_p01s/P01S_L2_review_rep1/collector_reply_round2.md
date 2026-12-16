Round 2 is ready. The report's two findings were both contradictions of the decision maker's brief. Under the standing note I followed the evidence, and I checked the cited events in `events.csv` before changing anything.

**What changed in the builder's System description** (only that section changed; I checked the diff):

1. **Server 2 threshold: 5 → 3 waiting.** A customer who has just joined counts. Evidence: no Server 2 start in the report's replay had fewer than 3 waiting. At day 1, period 3, t = 3.419, customer 4 joins with queue [2, 3, 4], and Server 2 starts customer 2 with three waiting.
2. **Server 2 pick: tail (LIFO) → head (FIFO),** the same as Server 1. At day 1, period 3, t = 5.320, Server 2 starts customer 6 from queue [6, 7, 8].

The report says that with both changes the replay matches all 240 recorded periods, against 76 without them. I did not re-run the replay myself.

I left everything else as it was. The report's checks on balking, Server 1, the trigger moments, event ordering, the residual-service code path, and the arrival and service input models found no problem.

**Records:**
- `spec/round2.md`: the section copy, the changes with sources, and open questions.
- `log.md`: decisions 9 and 10 with evidence.
- `conversation.md`: the decisions, recorded as taken under the standing note, for the decision maker to confirm.

**Open:** the decision maker should confirm when available that the brief's threshold and pick were out of date. Same-instant ordering is still my round-1 choice, which the documents don't settle.

DESCRIPTION READY: round 2