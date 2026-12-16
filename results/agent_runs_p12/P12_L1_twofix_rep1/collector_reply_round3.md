Round 3 is ready. The packing input model is now lognormal, not exponential, and nothing else in the collector's description changed.

**What changed and why**
- Round 2 fails stage 2. Configurations 1, 3 and 7 are rejected, and packing has the largest importance share (78.3%). Stage 1 passes, so I left the logic alone.
- The recorded pack times are not exponential. Over 1564 pack times the coefficient of variation is 0.40, where an exponential has 1.0. A KS fit gives 0.35 for an exponential, 0.04 for a gamma and 0.013 for a lognormal. The mean PIT for packing alone is about 0.5, so the problem is the spread, not the level.
- The new family is one lognormal for all pack times, fitted to the log of the recorded pack times. The in-progress rule follows the picking rule. Mean pack time is flat across order sizes and periods, so I did not add a dependence.

**Decision maker**
- This contradicts your prompt ("Pack times are exponential"). I followed the report and the data, as your note allows, and recorded it in `conversation.md`. If you want exponential back, tell me and I'll revert it.

**Things you should know**
- The pick-start rule in the description (the queue of at least 3, or the 6-minute head wait) was written by the logic fixer, not by me. I kept it as it is. It is not in the collector's Changes section, so the builder's rebuild will not see it as a change from me. Please check that the builder rebuilds correctly.
- The builder's file was edited only in the System description: the packing paragraph and the Changes line. The other sections were not touched.

I did not run the builder or the validation team, so the round-3 result is not known yet.

**Files**
- `spec/round3.md`: the System description as written, the changes and the open questions.
- `log.md` and `conversation.md`: the decisions and their evidence.
- `tmp/pack_check.py` and `tmp/extract_spec.py`: the pack-time check and the spec extraction.

DESCRIPTION READY: round 3