Round 2 is ready. The round 1 report had a clear logic error, so I changed the description, but I left the input models alone.

**What the report showed**
- Logic (Part 1): C1, C3, C4, C5, timing and bookkeeping had zero mismatches. C2, the choice between types when both are waiting, had 257 of 1091 decisions wrong. In every mismatch the real system took a Standard customer whose wait was under 5 minutes, and the model took a Premium customer.
- The report's table of Standard-waiting counts against the longest Standard wait shows the real threshold falls with the number of Standard customers waiting. The boundaries are 4.5, 4.0, 3.5, 3.0 and 2.5 minutes for 1 to 5 waiting, which is 5 − 0.5 × n_S.
- I checked the day 1, period 4 event at t = 6.885 in `events.csv`. Five Standard customers were waiting, and the longest had waited 2.64 min, above the 2.5 min threshold, so the real system took it. That matches the rule.

**What I changed**
- Rule 1 in the System description now reads: take the longest-waiting Standard customer if its wait w satisfies w ≥ 5 − 0.5 × n_S, where n_S counts the Standard customers waiting, including that customer. The threshold is never below zero, so with 10 or more waiting the rule always applies. Rules 2 and 3 are unchanged.
- The documents state a fixed 5 minutes. The report contradicts that, so under the decision maker's note I followed the evidence. The decision is recorded in `conversation.md` for the decision maker to confirm when available.

**What I did not change**
- Input models: Part 2 is confounded by the C2 logic error, and the report says it tells little about input models until the logic is fixed. The one configuration that fails after Holm correction (y2, service simulated, arrivals historical, p = 0.007) fits that explanation: the model made Standard customers wait longer than the real system did.
- Exponential service: kept, as in round 1. The data still don't fit it (CV 0.50), and this stays open in `spec/round2.md`.

**Files**
- Builder file: only the System description section was replaced. The text before and after the section is byte-identical to the round 1 version.
- `spec/round2.md`: description, changes, and open questions.
- `log.md` and `conversation.md`: round 2 entries.

Limitation: the exact linear form 5 − 0.5 × n_S is my best reading. Each boundary is known only to the report's 0.5-minute bins, and I did not test whether Premium waiting also affects the threshold. Round 2's report should test this.

DESCRIPTION READY: round 2