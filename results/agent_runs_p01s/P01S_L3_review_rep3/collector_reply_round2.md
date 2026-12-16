Round 2 is ready. The round 1 report contradicted three points in `user_prompt.md`, and under the decision maker's standing note I followed the evidence.

**Changes to the System description** (`spec/round2.md`, and the `## System description` section of `builder/CLAUDE.md`):
1. **Capacity is 8, not 7.** An arrival balks only when 8 are in the system.
2. **Server 2 starts with at least 3 waiting, not 5.** The "fewer than" wording in the trigger paragraph changed to match.
3. **Server 2 takes the head of the queue, not the tail.** Both servers are now first-come, first-served.

Everything else is unchanged: the Server 1 rule, the two Server 2 triggers, the same-instant order, the output definitions, and both input models (Poisson arrivals, lognormal service).

**Evidence:** I checked the events the report cites in `events.csv`, and they match the report. Day 1 period 4, t = 4.008732: customer 7 joins with 8 in the system, and customer 8 balks at t = 4.082836. Day 1 period 3, t = 3.419411: Server 2 starts customer 2, the earliest arrival, with 3 waiting. The full-log counts (the 1071 starts, the 114 balks, the 240-period replay) come from the report. I did not re-derive them, because the CLAUDE.md forbids reconstructing logic from the event log.

**Checks:** I read the builder file back. Everything outside the System description section is byte-identical to the round 1 version, and the line endings are unchanged.

**Logs:** the decisions are recorded in `conversation.md` as taken under the note, and in `log.md` with sources and confidence.

DESCRIPTION READY: round 2