I've prepared round 3. The report's failure is in the packing model, so I changed only that.

**What the report shows.** Round 2 passes stage 1 completely. Stage 2 rejects 3 of 7 configurations. Packing carries 78.3% of the distance, and the packing-only configuration (7) is rejected at p = 0.018. The mean PIT values are close to 0.5, so the problem is the shape of the packing times, not their level.

**What the data shows** (`tmp/pack_check.py`, 1564 pack times from `history.jsonl`):
- The exponential is rejected (KS D = 0.348).
- A lognormal fits (KS p = 0.94).
- Pack time does not depend on order size (Spearman −0.004).
- Its spread is about the same in every period, so I did not add a period grouping.

**What I changed in the builder's System description.** Pack times are now lognormal, with their own μ and σ fitted to pack times only, and the remaining time of an order already being packed is drawn as for picking. Nothing else in the section changed, and I read it back to confirm.

**Decision under the note.** This contradicts your prompt ("Pack times are exponential"). I followed the evidence as the note allows and recorded it in `conversation.md`. If you overrule it when you are back, the packing paragraph goes back to exponential.

**Things to know:**
- The logic clauses in the builder's description (the 3-order / 6-minute pick start rule and the check at the 6-minute instant) were written by the logic fixer, not by me. I kept them verbatim and did not list them in the Changes section, so the builder does not re-apply them.
- Open question 3 (does pack time depend on size) is answered by the data: no. Open questions 1, 2 and 4 (tie order, pooling of sizes, pick time by size) are still open and need your decision.

Files: `spec/round3.md`, `log.md`, `conversation.md`, `tmp/pack_check.py`.

DESCRIPTION READY: round 3