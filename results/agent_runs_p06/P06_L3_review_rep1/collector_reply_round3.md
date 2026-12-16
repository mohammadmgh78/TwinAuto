Round 3 is written. The round-2 report found one problem, and I changed the description to match the evidence.

**What changed**
- **Rule 3 is now deterministic.** When both types are waiting, let w be S\*'s wait at time t and nS the number of waiting Standard customers, counting S\*. If w + 0.5 × nS ≥ 5, the agent takes S\*; otherwise it takes P\*. I removed the random step function from round 2 and the `rng` draw with it.
- **Evidence:** the report found this rule gets 0 of 1,091 mixed decisions wrong in `events.csv`, against 257 wrong for a fixed 5-minute cut-off. The round-2 model reproduces the real start sequence in 151 of 240 periods, while the deterministic variant reproduces all 240 for every seed.
- **Unchanged:** the Premium rule (earliest-arrived), the lognormal service family and its remaining-service draw, the arrival model, the same-instant order, and the outputs. The report confirms the lognormal parameters match my recalculation.

**Files**
- The System description in `builder/CLAUDE.md` changed only inside its section, and the headings are intact.
- `spec/round3.md` holds the copy, the changes, and the open questions.
- `log.md` (D11) and `conversation.md` record the decision as taken under the standing note.

**Open for the decision maker when available**
- The constants 5 and 0.5 are the report's best fit, with zero errors on these data. The report asks for them to be checked against further records before they are treated as final, and none are available yet.
- I don't know the real basis for the rule. It is a formula over the number of waiting Standard customers, not a known policy.

I did not verify the rule against `events.csv` myself, since CLAUDE.md forbids reconstructing logic from the event log.

DESCRIPTION READY: round 3