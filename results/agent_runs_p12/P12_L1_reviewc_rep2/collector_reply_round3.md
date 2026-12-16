Round 3 is ready. The round 2 report raised one problem, and the data confirms it, so I changed the packing-time family.

**What changed:** packing times are now lognormal, not exponential. The description now says to fit μ and σ of the log pack time to all recorded pack times. For a packing already in progress, the remaining time uses the same conditioned draw as picking. Picking, the release rule and the depart recording are unchanged.

**Evidence:** I checked all 15 days of recorded packing times (1,564 packs), not just the two days the report used.
- Mean 2.51, but SD 1.00. An exponential with that mean would have an SD of 2.51.
- The exponential is rejected (KS 0.35). About 33% of packs would be under 1 minute, against 1.1% observed.
- A lognormal fits well (KS 0.013, p 0.94), with μ ≈ 0.849 and σ ≈ 0.376. A gamma fits worse (KS 0.038).

**Under the decision maker's note:** this overrides their stated "Pack times are exponential". I recorded it in `conversation.md` as taken under the note, with the evidence. If they overrule it, the description reverts to exponential.

**Open questions (in `spec/round3.md`):**
- The round 2 questions are still open: whether orders being picked count toward the release threshold of 3, the picks that waited more than 6 minutes, the "no separate event" reading in the builder's interface, and the pack-queue limit in busy periods.
- Whether packing time depends on order size. Not raised by a report, so unchanged.

**Files:**
- Builder's `CLAUDE.md`: two edits, both inside `## System description` (the packing paragraph and the changes list). The headings are unchanged.
- `spec/round3.md`, `log.md` and `conversation.md` are updated.
- One analysis script this round, `tmp/r3_pack.py`, within the limit of three.

DESCRIPTION READY: round 3