Round 2 is written. The validation report found one problem, and I changed the description on its evidence.

**What changed**
- **Below 5 minutes:** the real system sometimes serves a Standard customer ahead of a waiting Premium, and the share rises with the oldest Standard's wait (0.6% under 2 minutes, 51% at 4.5 to 5). The description now says that when a Premium is waiting and the oldest Standard has waited under 5 minutes, the agent takes the Standard with probability `p(w) = 1 / (1 + exp(-(a + b·w)))`. The parameters `a` and `b` are fitted by maximum likelihood to the real decisions in that case.
- **At 5 minutes and above:** unchanged. Standard goes first, deterministically. The real data agree (422 of 422).

**Evidence**
- I rebuilt the 1,335 real dispatch decisions from the event log. The counts match the report's.
- The fitted logistic gives a = −6.42 (se 0.51) and b = 1.38 per minute (se 0.13). Predicted and observed shares agree in every wait bin, and the fit is far better than a constant probability.
- I tested other candidate drivers: the agent's last-taken type, agent, day, period, queue lengths, the Premium's wait, queue-head type, and whether the same customer is passed over repeatedly. None adds explanatory power beyond the Standard's wait.

**Not resolved**
- The mechanism behind the below-5 behaviour is still unknown. The probabilistic rule matches the data but does not explain it. The decision maker should be asked when available. The options are listed in `spec/round2.md`.
- The probabilistic choice is my reading of the report, taken under the decision maker's note. It is recorded in `conversation.md` as a decision, not an answer.
- The end-of-day censoring point in the report is not a listed problem, so I did not change anything for it.

**Files**
- Builder `CLAUDE.md`: only the `## System description` section changed. The length matches the expected value, and the rest of the file is as before.
- `spec/round2.md`, `log.md` and `conversation.md` are updated.

DESCRIPTION READY: round 2