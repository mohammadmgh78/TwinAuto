Round 2 is written. The round 1 report found two rules in the description that the recorded data contradict, so I changed them as the decision maker's note directs.

**Changes**

- **Server 2 threshold:** Server 2 starts when idle and at least **3** customers are waiting (was 5). The report found that every check with 3 or more waiting and Server 2 idle led to a start, and none with exactly 2 did.
- **Server 2 queue order:** Server 2 takes the **front** of the queue, the customer who has waited longest, the same as Server 1 (was the most recently joined). The report found that all 1,071 Server 2 starts took the front.

Nothing else changed. The report confirmed the processing order, Server 1 rule, balking, outputs, and the service and arrival input models against the recorded data.

**Checks I made**

- I looked up the cited case in `events.csv` (day 1, period 3, t = 3.419411). The queue is [2, 3, 4] and Server 2 starts customer 2, which supports both changes.
- I did not re-derive the report's counts, since the collector rules do not allow reconstructing the logic from the event log.
- I verified the builder's `CLAUDE.md` by byte comparison: the prefix, heading, and everything after the System description section are identical to the round 1 version. Only the Server 2 sentence in that section changed.

**Files**

- `builder/CLAUDE.md`: System description updated.
- `spec/round2.md`: the description, changes, and open questions.
- `log.md`: decisions 11–13 with sources and confidence.
- `conversation.md`: the decisions taken under the decision maker's note, with the evidence.

The two changed rules now contradict `documents/user_prompt.md`. I flagged that for the decision maker to confirm when they are available.

DESCRIPTION READY: round 2