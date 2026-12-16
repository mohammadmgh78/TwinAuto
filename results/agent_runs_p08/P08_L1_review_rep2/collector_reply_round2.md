Round 2 is written. The validation report found two problems, and both are now in the builder's System description. The decision maker is unavailable, so I followed the evidence under the note and recorded it in `conversation.md`.

**Changes to the System description (only these two lines differ from round 1):**
1. **Queue threshold:** the Standard customer rule now applies at "at least 2 minutes", not 5. I re-checked this on the data. Of 590 decisions where the longest-waiting Standard customer had waited under 2 minutes, none was served first. The smallest wait at which a Standard customer was served first was 2.004 minutes.
2. **Patience:** one Weibull per customer type, each fitted from that type's data only, instead of one shared distribution. Kaplan-Meier survival at 5 minutes is 0.88 for Premium and 0.28 for Standard. This contradicts `user_prompt.md`, so the decision is recorded in `conversation.md` for the decision maker to overrule. The parameter values are left to the builder to fit.

**Not changed:** the report says Premium customers are sometimes served ahead of a waiting Standard customer above 2 minutes (about 20% of 2–5 minute cases). I reproduced the pattern but did not find its cause, so I did not write a rule for it. The report also says the collector should not write a rule from its evidence alone.

**Other open point:** the order of processing at the same instant is still my round-1 choice. The report did not test it.

**Files:**
- `spec/round2.md`: the description, changes, and open questions.
- `log.md`: each change, with the report lines and my data checks.
- `conversation.md`: the decisions taken under the note, plus questions for the decision maker.
- `tmp/r2_check.py` and `tmp/r2_patience.py`: the scripts behind my data checks.

DESCRIPTION READY: round 2