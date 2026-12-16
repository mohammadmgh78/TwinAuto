Round 2 is written. The validation report found two logic errors, and the evidence overrules two of the decision maker's statements. I followed the note and changed the logic.

**What changed in the System description**

- **Server 2 starts at 3 waiting, not 5.** The report's L4 table shows real starts at 3 waiting for every decision (739 of 739, none matched by the model) and none at 0–2 waiting. The cited event day 1, period 3, t = 3.419 confirms it: Server 2 starts with 3 waiting, counting the customer who has just arrived.
- **Server 2 takes the head of the queue (longest waiting), not the most recently joined.** This is the same as Server 1. The 120 queue-discipline mismatches fit this, and the cited events confirm it: on day 1, period 4 (t = 5.385) and period 11 (t = 6.193), Server 2 took the customer who had waited longest.
- **One clarification, no logic change:** a customer whose remaining service is zero or negative (for example from rounding) departs at `t_start`. This addresses the 1801 `ValueError` steps, which come from the replay's floating-point state, not from the rules.
- **Input models are unchanged.** The importance scores put 0.88–0.93 of the variation on logic, so the report says nothing about the arrival or service families.

**Things to check**

- The decision maker's "5" and "most recently joined" are overruled by the evidence. The decision maker should confirm both when they return. I recorded this in `conversation.md` and `log.md`.
- The report gives 0 mismatches for Server 2 at 5 waiting, yet 98 real starts against 69 model starts. The 1801 error steps may explain the gap. The next report should show whether it closes.
- The same-instant ordering is still a convention with no data evidence.

**Files**

- The builder's System description was replaced and checked: headings and all text outside that section are unchanged.
- `spec/round2.md`: the description copy, the changes and open questions.
- `log.md` and `conversation.md`: the decisions and their evidence.

DESCRIPTION READY: round 2