Round 2 is written. The report showed two logic mismatches, and I fixed both rules from its evidence. The input models are unchanged, because the report says the input-model results can't be read until the logic is clean.

**What changed in the System description**
- **Premium choice (C3):** the report's C3 table shows that every real Premium start (1838 of 1838) was the Premium customer who had waited longest. The model took the most recent caller, which the decision maker wrote. The rule is now earliest arrival.
- **Standard threshold (C2):** the rule is now "longest Standard wait + 0.5 × (number of Standard waiting) ≥ 5 min", instead of "wait ≥ 5 min". The report's two-quantity table gives this rule 982 of 982 decisions agreeing. The threshold of 5.5 instead of 5 disagrees with 101 of them. The slope of 0.5 is fitted from the table's bins, so it is the simplest value that fits, not a certain one.

**Decision-maker note:** the decision maker is unavailable, so under the standing note I followed the report's evidence on both points. Both departures from their written rules are recorded in `conversation.md` for them to overrule.

**Input models:** unchanged. The report's Part 2 flags two configurations (service simulated with Standard history, and Premium arrivals simulated with Standard arrivals and service history). Both involve logic-driven outputs, so I have not attributed them to the input models yet.

**Files**
- `builder/CLAUDE.md`: the agent-free rule section only; the other sections are unchanged.
- `spec/round2.md`: the description copy, the changes, and the open questions.
- `log.md`: each change, its report lines and its confidence.
- `conversation.md`: the two decisions taken under the note.
- `tmp/check_c2_rule.py`: the check of the candidate rule against the report's table.

DESCRIPTION READY: round 2