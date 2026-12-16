Round 2 is written, and the builder's System description is updated. The report found three logic errors in round 1. I followed the evidence, as the decision maker's standing note says.

**Changes from round 1**

1. **Capacity is 8, not 7.** An arrival balks only when 8 customers are in the system. The report found 114 balks, all with 8 in the system, and 162 accepted arrivals, all with 7 or fewer.
2. **Server 2 starts with at least 3 waiting, not 5.** The report found 1071 Server 2 starts with 3 to 6 waiting, and none with 0 to 2.
3. **Server 2 takes the head of the queue, not the tail.** All 1071 of its starts took the customer who has waited longest.

**What I checked**

I looked up the events the report cites in `events.csv`. They match the report: customer 7 is accepted and customer 8 balks at 8 in system, customer 2 starts on Server 2 with three waiting, and customer 6 starts on Server 2 when customer 2 departs. I didn't reconstruct the logic from the log myself.

The report also says that with the corrected rules, the replay matches the recorded event log in 238 of 240 periods. The other two differ only at rounding ties. The rest of the round 1 description (order of processing, Server 1 rule, check moments, arrival and service models) passed the report's checks and is unchanged.

**Files**

- `spec/round2.md`: the description, the changes, and the open questions.
- `conversation.md` and `log.md`: the decisions, each with its source and evidence. The three corrections are recorded as decisions taken under the standing note, to be confirmed by the decision maker when available.
- `builder/CLAUDE.md`: only the `## System description` section changed. I checked the section against the spec text and the other headings are intact.

The daily arrival-variance question from round 1 is still open. The report found no evidence against the Poisson model.

DESCRIPTION READY: round 2