Round 3 is written. The round-2 report's two round-1 problems are fixed, and the one remaining problem has a rule change, but the mechanism behind it is still unknown.

**What changed (rule 1 of *Agent becomes free*)**
- When the longest-waiting Standard customer has waited at least 2 minutes and a Premium customer is also waiting, the agent takes the Standard customer with probability p; otherwise it takes the longest-waiting Premium customer.
- p is a fitted parameter, defined in *Input models* 4 as the share of real decisions in that situation that took Standard. I did not state a value; the builder fits it.
- Below 2 minutes, or with no Standard waiting, the rule is the same as round 2.

**Why a probability**
- In the data, 362 of 460 such decisions (79%) took Standard. The rest took Premium, and none of the features I tested explain which.
- Round 2 described this as a deterministic rule, and the report found the same residual again, so the rule needed restating.

**Checks on the residual**
- Previous decision of the day, recent decision mix, agent's idle time, agent's last type, and the waits of the two customers: none separates the cases cleanly.
- One partial pattern: the Standard share is 86% after a Standard queue start (any agent) and 68% after a Premium one. This could be congestion, so I did not turn it into a rule and kept decisions independent.

**Open questions** (recorded in `spec/round3.md`, `conversation.md` and `log.md`)
1. The mechanism for the Premium takes above 2 minutes, and whether decisions are independent (the sequence pattern above).
2. Order of simultaneous events (from round 1; the reports don't address it).
3. Whether patience and service are constant over the day (still open).

The builder file was checked after splicing: only the System description section changed, the CRLF line endings are intact, and the text matches `spec/round3.md`.

DESCRIPTION READY: round 3