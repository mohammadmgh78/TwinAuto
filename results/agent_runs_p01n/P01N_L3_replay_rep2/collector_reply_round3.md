Round 3 is in the builder's System description. I changed the service family, because Part 2 shows it is wrong. The logic is unchanged, since Part 1 is clean.

**What changed**
- **Service: exponential → lognormal.** The report fails the configuration with arrivals historical and service simulated, for both outputs (y1 W 0.072 against 0.042; y2 W 0.070 against 0.040; Holm p = 0.003). The configuration with arrivals simulated and service historical passes, so service is the source. Service has importance 0.86 for y1 and 0.82 for y2.
- **Family choice from the data:** I checked the recorded service requirements. The lognormal fits (KS p = 0.27). The exponential (p ≈ 0), gamma (p = 0.002), Weibull (p ≈ 0) and inverse Gaussian (p = 0.025) are all rejected. The log-scale spread is similar across the 16 periods, so one pair of parameters covers the whole day and both servers.
- **Customers already in service at `t_start`:** the memoryless rule no longer holds for a lognormal. The full requirement is now drawn from the lognormal conditioned on exceeding the elapsed service.

**What I left alone**
- The arrival model (Poisson, one rate per period) passed in the "arrivals sim, service hist" configuration.
- The logic, since Part 1 has zero mismatches in every component.
- The all-simulated y1 result (Holm p = 0.020, mean PIT 0.49). It includes simulated service, so it is probably the same error. The report gives no rule-level evidence for a different change, so I made none. It is the first thing to check in round 4 if it still fails.

**Decision under the standing note**
The document names an exponential, and the report clearly contradicts it, so I followed the evidence. I recorded this in `conversation.md`. The decision maker should confirm the lognormal when available, because it overrules their document. The lognormal is the best family among those tested, not a proven one.

**Verification**
- Only the System description section of the builder's `CLAUDE.md` changed. Headings, the text before the section, and the text after it are byte-identical to the round 2 version. Line endings are unchanged.
- The description in `spec/round3.md` matches the builder file exactly.

**Files**
- `spec/round3.md`: description, changes with their report lines, and open questions.
- `log.md`, `conversation.md`: round 3 entries.
- `tmp/service_families.py`: the family fits.

DESCRIPTION READY: round 3