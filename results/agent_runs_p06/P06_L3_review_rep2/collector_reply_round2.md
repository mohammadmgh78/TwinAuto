Round 2 is written. The report's verdict was PROBLEMS FOUND, and I changed the description for all three problems it lists.

**Changes to the description** (`spec/round2.md` has the full text and the reasons)
1. **Premium choice:** the freed agent now takes the earliest-arrived waiting Premium customer. The description previously said the most recently called. The report's evidence is 198 of 198 matching decisions.
2. **Standard override threshold:** 3.5 minutes instead of 5. The report's evidence is that 3.5 minutes matches 96.2% of decisions against 88.5% for 5 minutes. The report gives 3.5 as the best fit and says any value from 3.5 to 4.0 fits about as well. If you know the exact value, it should replace 3.5.
3. **Service family:** lognormal instead of exponential. The report rejects the exponential and gamma and does not reject the lognormal. My round-1 check agreed. The rule for the remaining service of a customer already in service now draws from the lognormal conditioned on the service so far. The memoryless rule no longer applies.

Every other part of the description is unchanged. The builder's `CLAUDE.md` changed only in its System description section, which I checked against a backup.

**Open:** the report finds 85 of 2236 completion decisions (3.8%) that no threshold on the waits explains. The report gives no rule for them, so I added none. I did not reconstruct one from the event log, as the rules forbid.

**Decisions taken under the standing note** are recorded in `conversation.md`, and the report lines behind each change are in `log.md`. You should confirm or overrule all three when you are available.

DESCRIPTION READY: round 2