Round 3 is ready. The round-2 report is clean on logic, so its Part 2 results now say something about the input models. The failures come from the service model, so I changed the service family and nothing else.

**What the report showed**
- **Part 1 (logic):** zero mismatches in every component and no step errors. The Server 2 threshold of 3 from round 2 holds.
- **Part 2 (inputs):** the configurations that simulate service fail: all simulated for y1 (W 0.066 vs 0.040, p 0.003), and arrivals historical with service simulated for y1 (W 0.071) and y2 (W 0.069 vs 0.044, both p 0.003). The configuration with service historical and arrivals simulated passes. Service carries 0.80–0.83 of the importance, and arrivals 0.01–0.10.

**What I changed**
- **Service family:** exponential → gamma, with shape and scale fitted by maximum likelihood. One set applies to both servers and all periods. This matches the round-1 data check: CV 0.58, and the gamma fit has KS 0.027 against 0.248 for the exponential.
- **Remaining service of a customer already in service:** the memoryless shortcut no longer holds. It is now a gamma draw conditioned on exceeding the elapsed service.
- **Unchanged:** arrivals (Poisson per period, which passes Part 2) and all the logic.

**Decision and open point**
- The change overrides the exponential family the documents name. I made it under the standing note, because the report clearly contradicts that family and the decision maker is unavailable. The record is in `conversation.md`.
- If the next report still fails on service, the next candidate is a lognormal. I have not tested that.

**Files**
- `spec/round3.md`: the description, the changes with their evidence, and open questions.
- `log.md`: decisions 13–16 with their sources.
- `conversation.md`: the family change, recorded under the note.

I checked that only the System description section of the builder's file changed.

DESCRIPTION READY: round 3