Round 2 is written. The validation report found one logic error, and I've changed the description to fix it. I didn't change any input models.

**What the report showed**
- Part 1 found 257 mismatches out of 1,091 Standard-or-Premium decisions. All of them are in the type choice (C2). The other components (C1, C3, C4, C5, timing, bookkeeping) had zero mismatches.
- In every mismatch, the real system took a Standard customer while the model took a Premium customer, because the longest-waiting Standard customer had waited less than 5 minutes.
- The real switch points fall on exact half-minute edges. With 1, 2, 3, 4 and 5 Standard customers waiting, the real system takes Standard from 4.5, 4.0, 3.5, 3.0 and 2.5 minutes respectively. The model's fixed 5-minute rule was wrong for each of these.

**What I changed**
- Rule 1 now reads: take the longest-waiting Standard customer if its wait is at least `5 − 0.5 × n_S` minutes, where `n_S` is the number of Standard customers waiting, including that one. With 10 or more waiting, the check always succeeds.
- Under the decision maker's note, I followed this evidence and recorded it in `conversation.md` as their decision to confirm. If they overrule it, the rule goes back to 5 minutes.
- Part 2 had one rejected test: y2 with Premium simulated and Standard and service historical (Holm p = 0.014). I didn't change the input models for it. The report says Part 2 is confounded while Part 1 has mismatches. The mean PIT of 0.44 also points the same way as the logic error, since the model makes Standard customers wait too long. I'll re-test after the logic is fixed.

**Open points, recorded in `spec/round2.md` and `log.md`**
- The linear form `5 − 0.5 × n_S` is fitted from 1 to 5 waiting Standard customers. The report has almost no cases with 6 or more below 3 minutes, so the rule for larger queues is an inference.
- The reason for the falling threshold is unknown. I'll ask the decision maker when available.
- The same-instant ordering choice from round 1 still has no evidence either way.

**Files**
- `spec/round2.md` holds the description, the changes and the open questions. `spec/round1.md` is back to its round 1 text.
- The builder file's System description is replaced. Compared with round 1, the diff changes rule 1 and one sentence in the queue-discipline paragraph. It also removes a stray blank line that round 1 had after the heading.

DESCRIPTION READY: round 2