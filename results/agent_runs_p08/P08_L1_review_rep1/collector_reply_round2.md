Round 2 is written. Both problems in the round-1 report were real and are fixed in the builder's System description. The report's numbers reproduce exactly from `data/`.

**Changes**
1. **Standard-priority threshold: 5 → 2 minutes (inclusive).** Among the 1,050 decisions with a Premium and a Standard customer waiting, the 2-minute rule matches 952 (91%) against 694 (66%) for 5 minutes. 0 of 590 decisions with a Standard wait under 2 minutes take Standard, and 362 of 460 at 2 minutes or more do.
2. **Patience: still Weibull, but separate shape and scale for each type.** Premium: shape 2.45, scale 11.6 min. Standard: shape 2.47, scale 4.5 min. A common fit gives 1.94 and 6.8, and the likelihood-ratio test gives LR = 296 (p ≈ 6e-65). The builder fits the values; I did not copy them into the description.

Both changes follow the decision maker's note: the report's evidence clearly contradicts the document, and I recorded the decision in `conversation.md`, not asking the decision maker.

**Not fixed: 98 Premium takes above 2 minutes**
About 21% of decisions with a Standard waiting 2 minutes or more still take the Premium customer. I checked the Premium's wait, the queue counts by type, the agent, the period, and the type of that agent's previous customer. None separates these cases, so I left the rule at 2 minutes and listed this as open question 1 in `spec/round2.md`. The decision maker may know a condition I haven't found.

**Still open from round 1:** the order of simultaneous events, and whether patience and service times are constant over the day.

The description is checked: only the System description section changed, and the CRLF line endings are intact. Full records are in `spec/round2.md`, `log.md` and `conversation.md`; scripts are in `tmp/`.

DESCRIPTION READY: round 2