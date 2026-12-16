Round 2 is written. The validation report found one problem, and I changed the description to match it.

**Change:** Server 2 now starts a waiting customer when at least **3** customers are waiting, counting the front customer. The documents say 5. The change follows the decision maker's standing note, which says to follow the data where they clearly contradict the documents.

**Evidence:** I checked the event the report cites. On day 1, period 3, at 3.419411, customer 4 arrives. The queue is then customers 2, 3, 4, and Server 2 starts customer 2 at that same instant. A threshold of 5 cannot produce that start. I did not re-derive the value 3 from the log. That rests on the reviewer's replay, which I did not repeat.

**Other findings:** the report found no problem with capacity and balking, the Server 1 rule, event order, the service and arrival families, carry-over state, or the outputs. I kept all of these unchanged. The report also could not check the conditional remaining-service draw against data, because the history always gives the full requirement. I checked that draw by reading the code only, and the description keeps it as it was.

**Files:**
- The builder's System description has one changed line, the Server 2 threshold. I diffed the file and confirmed no other changes.
- `spec/round2.md` has the description, the changes, and the open questions.
- `conversation.md` and `log.md` record the decision and its evidence.

**Open questions** for the decision maker when available:
1. Confirm the threshold of 3, since the documents say 5.
2. Confirm the order of simultaneous events (departures first, then arrivals).
3. Confirm that the arrival rate is the same on every day.

DESCRIPTION READY: round 2