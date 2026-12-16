Round 2 is in the builder's System description. I changed two logic rules to match the validation report, and I left the input models alone.

**What changed**
- **Capacity: 6 → 8 in system.** The report shows arrivals admitted with 6 and 7 in system (210 and 162 decisions, all mismatched by the model), and every arrival with 8 in system balked (114 of 114). I checked the cited events in `events.csv` (day 1, period 4): customers 6 and 7 are admitted, and customer 8 balks.
- **Server 2 threshold: 5 → 3 waiting.** The report shows Server 2 starting customers when 3 or 4 were waiting, and never with 0 to 2 waiting. I checked the cited events (day 1, period 3): customer 4 joins making 3 waiting, and Server 2 starts customer 2 at that instant. The just-joined customer counts toward the 3.

**What I left alone**
- The Server 1 rule, the queue discipline, and the timing and bookkeeping rules all had zero mismatches, so they are unchanged.
- The input models are unchanged. Part 2 is confounded by the logic errors, as the collector rules say. The service-time doubt from round 1 is still open: the recorded service times do not fit an exponential. The next clean report is the first test that can settle it.

**Decision under the standing note**
The documents say 6 and 5. The report clearly contradicts both, so I followed the evidence. I recorded this in `conversation.md` as a decision taken under the note. If the decision maker has the rule from another source, they can override it.

**Verification**
- Only the System description section of the builder's `CLAUDE.md` changed. The headings, the text before the section, and the text after it are byte-identical to the round 1 version. Line endings are unchanged.
- The description in `spec/round2.md` matches the builder file exactly.

**Files**
- `spec/round2.md`: the description, the changes with their report lines, and the open questions.
- `log.md` and `conversation.md`: round 2 entries.

DESCRIPTION READY: round 2