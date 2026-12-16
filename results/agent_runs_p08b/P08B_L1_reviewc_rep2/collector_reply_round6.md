Round 6 is ready, but rule 1 stays exactly as it was in round 5. The round 5 report proposed a lower Premium threshold, and the full-log check does not support it.

**What I tested:** I searched every pair of Standard and Premium thresholds on all 15 days, using the 1,367 choices where both kinds of caller were waiting.
- The best pair is what the description already has: Standard 2.0 minutes, Premium 2.0 minutes, plus the 5-minute solo clause. It has 184 disagreements with the real starts.
- The report's suggested Premium threshold of 1.5 to 1.75 gives 197 to 198 disagreements. The report's evidence for it is a single start at 122.39.
- Without the 5-minute clause the fit is much worse (250). Alone, the 5-minute clause without the Premium condition gives 392. So the solo clause is supported, and the Premium condition is needed alongside the 2-minute clause.

**What I changed:** only the Changes subsection of the builder's description, which now says `None` for rule 1. The builder's round 5 code already implements the rule, so it needs no change. I checked the diff: only that line differs, and the CRLF endings are intact.

**Caveats:**
- The start at 122.39 is still in disagreement with the rule. The grid does not resolve it.
- The documents say 5 minutes and give no Premium condition. I kept the rule on the evidence under `decision_maker_note.md`, and the decision maker should review it when available.
- The `y4` Interface conflict is still open. It sits outside my section.

Spec copy: `spec/round6.md`. Log and conversation are updated.

DESCRIPTION READY: round 6