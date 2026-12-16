Round 2 is written. The validation report found one wrong rule, and I changed it.

**The change:** Server 2 starts a waiting customer only when at least **3** customers are waiting, not 5. This applies in the Start rules and in step 3 of the processing order. The report replays all 240 periods: with 3 they match `events.csv` event by event, and with 5, 164 periods diverge. I checked the instant it cites (day 1, period 3, t = 3.419) in `events.csv`: customer 4 joins with customers 2 and 3 already waiting, and customer 2 starts on Server 2 at that instant. That is three waiting after the join, as the report says.

**Why I followed the report:** the decision maker's note says to follow the evidence when a report clearly contradicts the documents. The documents still say 5, so the decision maker should confirm 3 when available. I recorded this in `conversation.md` and listed it under open questions in `spec/round2.md`.

**Unchanged:** the arrival and service input families, the same-instant processing order, and the remaining-service draw. The report found no problem with them. The report did not test the order of Server 1 and Server 2 starts at the same instant, because the data contain no such case. The description keeps the order as written.

**Files**
- `C:\TwinAutoRuns\P01N_L1_review_rep1\builder\CLAUDE.md`: only the two places with the threshold changed. I checked that the System description matches `spec/round2.md` line for line, and the headings are intact.
- `spec/round2.md`: the round 2 description, changes from round 1, and open questions.
- `log.md` and `conversation.md`: the decision, its evidence and its source.

DESCRIPTION READY: round 2