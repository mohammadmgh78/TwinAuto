Round 3 is ready. The packing input model is the only thing I changed in the builder's description.

**What changed**
- Packing time changed from exponential to lognormal, one distribution for all orders. The builder fits μ and σ of the log pack time.
- The rule for an order already in packing is the same as for picking: a lognormal draw conditioned on the elapsed time.
- The round 2 report rejects configuration 7 (packing simulated alone, W 0.2351 against a bound of 0.2159), and packing has a 78.3% importance share.
- The decision maker's note applies. The data contradict "Pack times are exponential" in `user_prompt.md`. On days 1–15 (n = 1559 pack times), the KS distance from an exponential is 0.348, and from a lognormal 0.014. The coefficient of variation is 0.40, not 1. Mean PIT for the four outputs in that configuration is near 0.5, so the error is in the spread, not the level.
- Pack times show no clear dependence on order size or period, so I did not add one.

**Not changed**
- The logic. The pick gate in the builder's description (3 orders or a 6-minute wait) was written by the logic fixer. I kept it. The builder file's "Changes from the previous version" section still says "None (first version)" for it, which is the logic fixer's section to update, not mine. I'll flag this to the decision maker.
- Pick times are unchanged. The report does not raise them.

**Files**
- Builder description: only the packing paragraph and its changes line differ from the previous version (checked by diff; CRLF endings kept).
- `spec/round3.md`, `log.md` (Round 2 section) and `conversation.md` (Round 3 entry) are updated. The conversation entry is recorded as taken under the note.
- `tmp/pack_check.py` and `tmp/apply_round3.py` are my scripts. `tmp/builder_CLAUDE_before_round3.md` is a backup copy of the builder's instruction file, made so I could diff it. Delete it if you prefer no copies of that file in this folder.

I could not run the validation myself. Round 3 is for the validation team to check.

DESCRIPTION READY: round 3