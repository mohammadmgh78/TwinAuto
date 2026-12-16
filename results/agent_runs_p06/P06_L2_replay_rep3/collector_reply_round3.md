Round 3 is written. The validation report found no logic errors, but Part 2 shows the service model is wrong, so I changed the service family from exponential to lognormal.

**What the report shows**
- **Part 1 (logic):** zero mismatches in every component (C1–C5, timing, bookkeeping). The round 2 threshold rule holds.
- **Part 2 (input models):** the only failing configuration is arrivals historical with service simulated. For y2, W = 0.061 against a 95% level of 0.041, Holm p = 0.021. Service carries 0.66 (y1) and 0.69 (y2) of the importance. Every configuration with service historical passes.

**What changed in the description**
- **Service requirements:** lognormal. The log of the service requirement is normal with mean m and standard deviation s, fitted by maximum likelihood on the logs. One constant distribution across the day, both types and all agents.
- **Customers already in service:** if the total is unknown, its total is drawn from the lognormal conditional on exceeding the elapsed time (inverse CDF on (F(e), 1)). The exponential's memoryless shortcut no longer applies.
- **Logic and arrivals:** unchanged.

**Why lognormal:** among the candidates I compared on the recorded service times, it has the lowest AIC (15,114 against 15,136 for inverse Gaussian, 15,283 for gamma, 15,883 for Weibull, 19,204 for exponential) and the best KS fit (p = 0.97). The inverse Gaussian fits almost as well (KS p = 0.46), so it is the next candidate if this one fails. The log-mean is stable across the 16 periods, so one constant distribution is used.

**Decision taken under your note:** the document says exponential, but the report's evidence contradicts it for this output, so I followed the evidence. This is recorded in `conversation.md`. You have not been asked.

**Open:**
- The in-service rule is derived from the lognormal, and no report has tested it yet.
- The round 2 Standard threshold still has no evidence beyond five Standard customers waiting.

**Checks:** the builder's System description matches `spec/round3.md` exactly. The file keeps its CRLF endings, and the replacement only touches the text between the System description heading and the next heading. Updated files: `spec/round3.md`, `log.md`, `conversation.md`.

DESCRIPTION READY: round 3