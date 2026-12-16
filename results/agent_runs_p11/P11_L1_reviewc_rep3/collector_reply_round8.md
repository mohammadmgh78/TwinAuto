Round 8 is written to the builder's `## System description` section, which matches `spec/round8.md`. The headings are intact.

**Why this change:** the round 7 report found the model unchanged from round 6. My round 7 "Changes" line asked the builder to do nothing, so it did nothing. The day factor is the one place where the model's behaviour is still wrong. The data show busy days carrying the long waits, with a correlation of 0.78, so the description's direction is right. The likely fault is in the builder's arithmetic.

**What the description now says:**
- The rate of a call is `λ_p` × `m`, with `m` = (A + 20) / (E + 20). The rate is multiplied by `m`, never divided. A busy day has `m` above 1, and a quiet day has `m` below 1.
- The "Changes" line tells the builder to check its code against this exact form and change it if it differs, including if it divides by `m` or swaps `A` and `E`.

**Not changed:**
- **Consultation fit:** the data mean is 10.17 minutes overall, so the fit is not the cause of the aggregate gap. The reviewer's day-13 hand count of about 12 minutes is one day's sample.
- **Constant 20:** this is my own choice, not the decision maker's. It may be too weak, because the long waits sit on only three days. This is flagged for the decision maker.

**Still open for the decision maker** (recorded in `conversation.md`): the day factor and its constant; the 30-minute priority rule, which contradicts `user_prompt.md`; the consultation difference by class (urgent 14.1 minutes, routine 8.6); the "30 or more" tie; the round 1 open questions; and which data folder the builder reads.

**Process note:** no data scripts ran this round. The day-factor direction was already checked in round 7.

DESCRIPTION READY: round 8