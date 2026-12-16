Round 3 is written. The round 2 logic check was clean, but the service input model failed, so I changed the service family and did not end with `NO CHANGE`.

**What the round 2 report showed**
- **Part 1 (logic):** 0 mismatches and 0 errors in 9132 steps.
- **Part 2 (input models):** the only failing configuration is the one where arrivals are historical and service is simulated. It fails for both outputs (y1: W 0.055 against 0.038, Holm p = 0.021; y2: W 0.064 against 0.043, p = 0.021). Mean PIT is 0.46 and 0.48, below 0.5, so the simulated waits are too long. Service carries 0.62–0.68 of the importance. Every other configuration passes.

Since the logic is now verified, this failure isolates the service model. The documented exponential has CV 1.00, while the recorded service times have CV 0.50.

**Change**
- **Service family:** exponential is replaced by a lognormal, with one pair (m, s) for all agents, both types and periods. I chose it from the recorded service times, since the documents do not name a replacement. Among the common families it has the best log-likelihood (−7555, against −9601 for exponential, −7640 for gamma and −7566 for inverse Gaussian). Its KS D is 0.007, against 0.29 for exponential. Its 5/50/95% quantiles (1.25/2.69/5.82 min) match the data (1.26/2.68/5.82). The shape is stable across half-days and day groups.
- **Remaining service of a customer in service:** the exponential's memorylessness no longer holds, so the remaining time is now drawn from the lognormal conditioned on exceeding the elapsed time, by inverse transform.
- **Unchanged:** all logic rules, the event order, the outputs and the Poisson arrival model.

**Decision under the decision maker's note:** the documents name exponential, and this report clearly contradicts it, so I followed the evidence. I recorded it in `conversation.md` and `log.md` for the decision maker to confirm. The next validation report will show whether the lognormal passes.

**Files**
- `builder/CLAUDE.md`: only the `## System description` section changed. The bytes outside it are identical, and the section has no stray headings.
- `collector/spec/round3.md`: the description, the changes and the open questions.
- `collector/log.md` and `collector/conversation.md`: round 3 entries appended. The earlier entries are intact.
- `collector/tmp/`: the family-comparison scripts.

DESCRIPTION READY: round 3