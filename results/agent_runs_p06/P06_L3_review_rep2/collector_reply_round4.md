Round 4 is written. The round-3 report had one problem: the Case C choice is deterministic and depends on the number of waiting Standard customers as well as the wait.

**What changed in the description**
- **Case C (both types waiting):** the agent takes the longest-waiting Standard customer S* if w + 0.5 × nS ≥ 5, where w is S*'s wait and nS is the number of waiting Standard customers, counting S*. Otherwise it takes the earliest-arrived Premium. This matches all 1091 recorded Case C decisions in the report.
- **Removed:** the probability table from round 3, the random draw, and the choice-draw input rule. The completion rule now uses no randomness.
- **Unchanged:** Cases A and B, the Premium order, the lognormal service model, the in-service rule, the arrival model, the event order and the outputs.

**Caveats**
- The report gives no mechanism for the 0.5 coefficient and the constant 5. It found them by testing a grid, and no other grid point matches all the decisions. I used them as given.
- The rule is what the data show. It is not a rule from the documents, which describe a 5-minute threshold on the wait alone.

**Decisions under the standing note** are recorded in `conversation.md` and `log.md`. Please confirm or replace the Case C rule when you are available. Your earlier decisions on the lognormal service family, the Premium order and the threshold are also still open.

DESCRIPTION READY: round 4