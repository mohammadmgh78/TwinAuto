Round 2 is written. The round 1 report's logic mismatches led to one change, and the input models are unchanged.

**What changed**
- **Rule 1 of "Agent becomes free":** the wait threshold now depends on the number of Standard customers waiting, n_S (counting all of them). A Standard customer is taken if its wait is at least 5 − n_S/2 minutes. The fixed 5-minute rule is replaced.
- **Why:** Part 1 has 257 type-choice (C2) mismatches. In every one, the real system took a Standard customer and the model took a Premium one. The report's cell table fits the threshold T(k) = 5 − 0.5k, giving 4.5, 4.0, 3.5, 3.0 and 2.5 minutes for n_S = 1 to 5. The rule matches all 96 non-empty cells, and it also predicts the six example mismatches the report cites.
- **Input models:** unchanged. Part 2 was computed with logic mismatches present, and CLAUDE.md says to fix the logic first. Its one low p-value (y2 with the Premium and Standard arrivals and the service times simulated, Holm p = 0.014) is not acted on yet. The next report will show whether it persists.

**Decision under the standing note:** the report clearly contradicts the documents' "at least 5 minutes" rule, so I followed the evidence and recorded it in `conversation.md`. The decision maker has not been asked.

**Open points for the decision maker**
- The exact form of the threshold for large queues. Cells with n_S of 6 or more and waits below 3 minutes have almost no data, so the rule for n_S ≥ 10 (always take Standard) is an extrapolation.
- Whether n_S includes the Standard customer being considered. The description says yes; the report does not state it.
- The tie order at the same instant is still unchanged from round 1. Part 1 does not test it yet.

**Files**
- `spec/round2.md`: the description copy, with the changes and open questions.
- `log.md`: decision 7 with its report evidence.
- `conversation.md`: the decision taken under the note.
- `tmp/check_threshold_r1.py`: the cell check.
- `builder/CLAUDE.md`: only the `## System description` section was replaced. The prefix and suffix bytes match the original file.

DESCRIPTION READY: round 2