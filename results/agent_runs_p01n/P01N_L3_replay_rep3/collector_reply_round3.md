Round 3 is ready. The round 2 report's Part 1 is clean and Part 2 now points at the service input model, so I changed service from exponential to lognormal.

**Validation results**
- **Part 1 (logic):** zero mismatches in every component, so the round 2 logic changes (capacity 8, Server 2 threshold 3) are verified. No logic change this round.
- **Part 2 (inputs):** the configurations that simulate service fail (all simulated y1 p = 0.020; arrivals historical with service simulated: y1 p = 0.012, y2 p = 0.006). The configuration with service historical passes. Service carries 0.91 of y1 importance and 0.78 of y2.

**Change: service is lognormal, not exponential**
- The decision maker stated exponential, and the report contradicts it. Under the note I followed the evidence.
- I chose the family from the 4471 recorded service times in `tmp/svc_fam.py`. Exponential (KS p ≈ 1e-242), Erlang-k for k = 1–5, gamma (shape 3.50) and Weibull are all rejected. Uniform is ruled out because recorded services reach 10.2 minutes, above twice the mean. Lognormal is not rejected (KS p = 0.27).
- The lognormal is not memoryless, so the rule for a customer already in service at the period start changed. The remaining time is now drawn from the lognormal conditional on the elapsed service.
- Arrivals (Poisson per period) are unchanged; Part 2 passes in the configurations that depend on them.

**Files**
- The builder's Input models section is updated, and I checked that its System description matches `spec/round3.md` exactly.
- `spec/round3.md`, `log.md` and `conversation.md` have the round 3 entries.

**For the decision maker when they return:** confirm the lognormal change. Lognormal is the best of the families I tried, not a proven fit, so the next report may still reject service.

DESCRIPTION READY: round 3