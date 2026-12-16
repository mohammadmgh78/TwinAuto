Round 3 is written. The round-2 report's problem was that the model always takes the waiting Standard customer when it has waited 2–5 minutes, while the real system does so 78% of the time. I changed that band to a probability, and I also checked the data for a deterministic driver.

**Changes to the System description (rule and input model only):**
1. **Rules for choosing a customer, now four steps:**
   - Standard head waited 5 minutes or more: take the Standard customer.
   - Standard head waited 2 to 5 minutes and a Premium customer is waiting: take the Standard customer with probability `p`, otherwise go on to the Premium customer.
   - Otherwise, a Premium customer if one is waiting.
   - Otherwise, the Standard customer.
2. **New input model:** `p` is a single Bernoulli probability, the same in all periods and days. The builder fits it as the share of such decisions in which the Standard customer was taken.

**Evidence:**
- Of 454 real decisions in the 2–5 minute band, 356 took the Standard customer (0.784). By day the share ranges from 0.65 to 0.86.
- At 5 minutes or more, all 6 real cases with both types waiting took Standard. That is a small sample, so the 5-minute split is weakly supported.

**Not resolved:**
- **Driver of the Premium-first cases:** I checked the Premium head's wait, the previous decision, the number of each type in service, and recent starts. The Premium head's wait shows the clearest pattern: Standard is taken 63–71% of the time when the Premium head has waited under 3 minutes, and 96–100% at 3 minutes or more. The previous decision also has an effect (0.87 after a Standard decision, 0.67 after a Premium one). None of these gives a clean rule, so I did not write one.
- **Output fit:** the round-2 report's own simulation suggested about 0.87 would fit the outputs better than the observed 0.78. I used the observed share, since that is what the data measures. If the next report still shows Premium waits too low, that gap is the likely reason.

**Files:**
- `spec/round3.md`, with the description, changes, and open questions.
- `log.md`, with each change and its data check.
- `conversation.md`, with the decisions taken under the note and questions for the decision maker.
- `tmp/`: the analysis scripts.

DESCRIPTION READY: round 3