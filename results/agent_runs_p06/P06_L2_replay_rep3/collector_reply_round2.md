Round 2 is written. The validation report had logic mismatches, so the description changed in one rule. I didn't change the input models, because the report's input-model tests are affected by those logic errors.

**What changed**
- **Rule 1 (Standard threshold):** the oldest Standard customer is taken when its wait `w` satisfies `w + n/2 ≥ 5`, where `n` is the number of Standard customers waiting. The threshold is 4.5 min with one Standard customer waiting, 4 with two, 3.5 with three, 3 with four, and 2.5 with five. The old fixed 5-minute rule was the source of all 257 C2 mismatches, where the real system took a Standard customer earlier than the model.
- Rules 2 and 3, the arrival and idle rule, C3, C4, C5, timing and bookkeeping are unchanged. The report shows zero mismatches for all of them.

**Why this formula:** the report's table by Standard queue length and longest Standard wait shows the real system taking Standard at these first waits. Each threshold matches the 0.5-minute bins. Waits of 5 minutes or more agree with the model throughout.

**What I did not change**
- **Service family:** still exponential. The only Holm-significant Part 2 result (p = 0.007) includes simulated service, but the report says Part 2 mixes in the C2 logic errors. I'll re-check it once the logic matches.
- **Arrivals:** Poisson per period, unchanged. Every configuration with simulated arrivals stays below the 95% level.

**Decisions taken under your note (you were unavailable):**
- The document says "at least 5 minutes". The report's evidence contradicts it, so I followed the evidence. This is recorded in `conversation.md`.
- The service family stays exponential, as explained above.

**Open for later:**
- The threshold for queues of 6 or more Standard customers is extrapolated, because there are few cases at short waits. The exact step per customer is bracketed by the report's 0.5-minute bins, not measured.
- The service distribution conflict from round 1 is still open. If the next report shows the service configuration failing once the logic matches, I'll change the family to match that report.

**Checks:** the builder file keeps its CRLF endings. Its System description matches `spec/round2.md` exactly. Its other sections were not touched by the replacement script, which only rewrites the text between the System description heading and the next heading. Updated files: `spec/round2.md`, `log.md`, `conversation.md`.

DESCRIPTION READY: round 2