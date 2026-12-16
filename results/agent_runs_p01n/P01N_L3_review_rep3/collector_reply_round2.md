Round 2 is written. The validation report found three problems, and I changed the description for all three.

**Changes made (each on the report's evidence)**
1. **Balking:** an arrival now balks when 6 customers are *waiting*, not when 6 are in the system. The system can hold up to 8. The report found all 114 recorded balks happen with 6 waiting and both servers busy.
2. **Server 2 threshold:** Server 2 starts when at least 3 customers are waiting, not 5. The report's replay with threshold 3 matches all 240 recorded periods.
3. **Service family:** changed from exponential to lognormal, with one pair of parameters for both servers and all periods. I checked this myself on the recorded service values: the lognormal fits (KS p ≈ 0.27), and the gamma the round-1 notes considered does not (p ≈ 0.002). Remaining service for a customer already in service is now drawn from the lognormal conditional on exceeding its elapsed time.

**Unchanged:** the Poisson arrival model with one rate per period, the Server 1 rule, the output definitions, and the order of simultaneous events. The report accepts the first three. The report did not test the order of simultaneous events, so it stays an open question.

**Decision for the decision maker to confirm**
The service-family change goes against the document, which names exponential. The note allows following the evidence when a report clearly contradicts the description, so I made the change. I recorded it in `conversation.md` as a decision under the note. If the decision maker overrules it, the round-1 exponential text is in `spec/round1.md`.

**Files**
- Builder file: only the `## System description` section changed. The text before and after it is byte-identical to the copy I saved, and CRLF line endings are kept.
- `spec/round2.md`, `log.md` and `conversation.md` are updated.

DESCRIPTION READY: round 2