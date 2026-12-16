Round 3 is written. The round-2 report had one problem: the Standard-versus-Premium choice is gradual, not a sharp cut.

**What changed in the description**
- **Completion rule:** the rule is now in three cases. If no Premium is waiting, the agent takes the longest-waiting Standard. If no Standard is waiting, it takes the earliest-arrived Premium. If both are waiting, the agent takes the Standard with probability p(w), where w is that Standard's wait. The probabilities come from the report's binned table, which ranges from 0 below 2.5 minutes to 1 from 4.5 minutes.
- **Random draw:** one uniform draw per case where both types are waiting, taken from `rng`.
- **Unchanged:** the Premium order, the lognormal service model, the in-service rule, the arrival model, the event order and the outputs.

**Why the form changed, not just the value:** this is the third report on the same decision. Round 2 only moved the cut from 5 to 3.5 minutes, and the data show the switch is gradual.

**Caveats**
- I did not fit p(w) myself. The collector rules forbid tabulating waits from the event log to infer which customer is served. The table is the validation team's binned fractions, so it reproduces the rates but not the mechanism. Each individual choice will not match the recorded log.
- The 0.60 and 0.52 values in the 3.5–4.0 range are non-monotone. I kept them as reported.

**Decisions under the standing note** are recorded in `conversation.md`. You should confirm or overrule them, along with the earlier ones on the Premium order, the 3.5-minute threshold and the lognormal family, when you are available.

DESCRIPTION READY: round 3