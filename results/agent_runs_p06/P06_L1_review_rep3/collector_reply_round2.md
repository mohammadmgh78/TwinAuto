Round 2 is ready. The validation report had one problem, and I've changed the description to fix it.

**What changed**
- **Dispatch rule 1:** the Standard threshold is now `w(S*) ≥ 5 − 0.5 · n_S` minutes, where `n_S` is the number of Standard customers waiting at the dispatch instant, counting S*. It was a fixed 5 minutes. Rules 2 and 3, the same-instant order, the outputs and the input models are unchanged, since the report found no other problems.
- **Formula edge:** the description now states that the threshold may be 0 or negative when `n_S` is 10 or more. This follows from the formula and is not from the report.

**Evidence checked**
- I looked up the event the report cites, `1,4,6.884954,start,5,S,1` in `events.csv`. It matches the report: Standard customer 5 starts on agent 1 while Premium customer 12 is waiting.
- The largest Standard queue at a period start is 5, so the recorded period-start states don't reach the case where the threshold drops to 0 or below.
- I did not open the builder's submission folder or re-run the report's fits. I relied on the report's counts: the fixed 5-minute rule gives 257 wrong decisions out of 2,236, and the formula gives 0 errors over the 1,091 decisions with both types waiting.

**Decision against your stated rule**
Your document says "at least 5 minutes", and the report's evidence contradicts that. Under your standing note I followed the evidence and recorded it in `conversation.md`. If you prefer the 5-minute rule, it needs to go back in, and the report says it produces 97 or more wrong decisions.

**Files**
- `builder/CLAUDE.md`: only the System description body changed. Headings are unchanged.
- `spec/round2.md`: the description, the changes from round 1, and the open questions.
- `log.md`: decisions 9–11, each with its source.
- `conversation.md`: the round-2 record.

**Open for you when you're back:** how the formula should behave when `n_S` ≥ 10, plus the three round-1 questions (same-instant order, constant rate within each period, constant service over the day).

DESCRIPTION READY: round 2