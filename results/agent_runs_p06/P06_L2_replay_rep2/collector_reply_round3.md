Round 3 is ready. The round 2 report's logic check came back clean, and the one clear failure is in the service-time model, so I changed that family.

**What the report showed**
- **Part 1 (logic):** zero mismatches in every component and no simulator errors. The Standard-threshold rule (`5 − 0.5 × n_S`) from round 2 stays unchanged.
- **Part 2 (input models):** with service simulated and everything else historical, both outputs fail. y1 has W 0.055 against a 0.038 limit (Holm p 0.021), and y2 has W 0.064 against 0.043 (p 0.021). Service carries 62–68% of the importance, and mean PIT is below 0.5, so the model overpredicts waits. Round 1 showed the same row, but its logic errors made it inconclusive. The logic is now clean, so this result stands.

**What I changed**
- **Service family: exponential → lognormal.** I chose it from the recorded service requirements, since none of the documents or reports name a replacement. The KS fit for lognormal gives p = 0.97. Gamma (shape 4.7) gives p ≈ 0, Weibull p ≈ 0, and the exponential p ≈ 0. Lognormal also has the lowest AIC. Parameters are fitted by maximum likelihood to ln X.
- **Remaining service of a customer in progress:** the exponential was memoryless, but the lognormal is not. The builder now draws the remaining time from the lognormal conditioned on exceeding the elapsed time, using inverse transform.

**Decisions under the decision maker's note**
- The service-family change overrides the documented exponential. Evidence and the choice are recorded in `conversation.md` and `log.md` (decision 15). If the decision maker disagrees, the next step is to review this decision, not to revert it silently.

**Files**
- `builder/CLAUDE.md`: only the System description changed (diff checked against the original; headings intact).
- `spec/round3.md`: the description, changes, and open questions.
- `log.md` and `conversation.md`: round 3 entries.
- `tmp/service_families.py`: the family comparison.

**Still open**
- Round 4 must show the service rows passing. If they still fail, the next thing to examine is the family's parameters.
- The threshold for n_S ≥ 6 has few data points.
- Same-instant order (departures before arrivals, Premium first) is still my assumption.

DESCRIPTION READY: round 3