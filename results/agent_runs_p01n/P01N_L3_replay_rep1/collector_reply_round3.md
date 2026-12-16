Round 3 is written. Part 1 of the round 2 report was clean, and Part 2 rejected the service input model, so I changed that family. I didn't change anything else.

**Change to the description** (in `builder/CLAUDE.md`, System description section only; I checked that the rest of the file is byte-identical):
- **Service requirements: exponential → lognormal**, one parameter set for the whole day. Estimated by maximum likelihood on the log of the recorded requirements.
- **Remaining service of a customer already in service** (no requirement given): now a conditional lognormal draw, given that the requirement exceeds the elapsed time. The exponential's memorylessness no longer applies.

**Why this family:** The configurations with simulated service failed (p = 0.003 for y1 and y2 with historical arrivals; p = 0.020 for y1 with everything simulated). Service carries 82–86% of the importance. Arrivals with historical service passed (p = 0.18 and 0.74). The recorded service times fit a lognormal (KS D = 0.015, p = 0.27) and not an exponential (D = 0.248). The exponential's 5% quantile is 0.08 against 0.54 recorded. The report doesn't name a family, so I chose the best fit among exponential, gamma, Weibull and lognormal.

**Not changed:** the logic (Part 1 has 0 mismatches), the arrival process (Poisson, one rate per period, which passed Part 2), and the single service-parameter set (no period variation found, p = 0.54).

**Files:** `spec/round3.md` (description, changes, open questions), `log.md` (round 3 entries with report lines and evidence), `conversation.md` (the decision made under the note, with evidence).

The decision maker's document says exponential, so this overrides it under the note. They can overrule it, and the validation team will test the lognormal in round 3.

DESCRIPTION READY: round 3