Round 6 is prepared, but I did not change the description. The round 5 report found the same congestion problem a fourth time, and it names arrivals as a candidate, which the data support. I could not write that candidate as an exact rule, so the description is unchanged.

**What the data show this round**
- **Arrivals are overdispersed by day.** Daily arrivals have a mean of 65.3 and an sd of 13.3. A Poisson process would give an sd of 8.1. Days 10 and 11 had 99 and 87 arrivals. This is the most likely cause of the congestion gap.
- **Doctor load is moderate.** Utilisation is 0.72 for Doctor 2 and 0.61 for Doctor 3. Peak periods run at about 63% per doctor. The long waits therefore come from variability, not average load.
- **Ruled out:** the round 5 refit reproduced the round 4 parameters, so the fit is not the cause. The recorded doctor wait equals start minus triage end (0.0 difference), so the wait definition is right. Carry-over between periods matches the data.

**Why I did not change the description:** a day-level arrival multiplier would need the day's multiplier carried from one period call to the next. The builder's interface passes only `state` and `today`, so there is no exact rule I can write. It would also change the Poisson-per-period family the decision maker wrote, and no report clearly contradicts that family as a rule. This departs from the rule that a problem in a report must lead to a description change, so I am flagging it here.

**Files:**
- `spec/round6.md`: the description, which is the round 5 text, plus open question 3 with the options.
- The builder's `## System description` section matches `spec/round6.md`. Its Changes section now says `None`, so the builder should not change code this round. The headings are intact.
- `log.md` and `conversation.md`: round 6 entries.

**For you to decide:** whether to allow day-to-day variation in arrivals. The options are a day-level multiplier, which needs the interface to carry the day's value, or accepting the gap as a finding. Also still open for the decision maker: the 30-minute promotion for routine patients, the consultation difference by class (urgent 14.1 minutes, routine 8.6), the "30 or more" versus "more than 30" tie, the round 1 open questions, and which data folder the builder reads.

**Process note:** this round used two analysis scripts in `tmp/`.

DESCRIPTION READY: round 6 (unchanged; see the decision above)