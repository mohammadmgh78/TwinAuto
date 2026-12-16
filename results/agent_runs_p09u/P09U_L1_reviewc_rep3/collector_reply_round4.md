Round 4 is ready. The round 3 report raised three items. Two are handled by the description, and the main congestion cause still needs your decision.

**What changed in the builder's description** (only the System description section changed, checked by diff):

1. **Agent 3's state at the start of a period now comes from `today['completions']`**, the last server-3 entry. The rule is the same, but the source is now named, so the 10-minute window carries across periods. The builder must confirm its driver keeps that list. I cannot see its code.
2. **Rule 4's scope is written down.** A call that arrives when others are already waiting is taken by Agent 3 only at 4 or more waiting, as the documents say. The data contain no case of 1–3 waiting with Agent 3 idle inside the window, so they cannot test this either way.

**Two report items I checked and rejected:**
- **Bursty arrivals.** The 30-minute counts within each period have variance/mean 1.02 across the 15 days, so they are Poisson. Burstiness is not the cause.
- **The 10-minute window's source.** The report's 8.5–18.5 minute bounds came from two examples. The full data give a tighter bound of (9.45, 10.03]. Ten minutes is inside it, but it is not in your documents, so please confirm it.

**Still open: the congestion gap (report Problem 1).** Model queues are still too short, and the data show why. The mean number of calls per half-hour period runs from 10 to 24, and one constant rate does not fit that (chi-square 326 on 15 df). The prompt states one rate for the whole day. The report does not clearly contradict that rule, so under your note I have not changed it. This is now the fourth round with thin tails, so your decision matters:
- **(a)** keep one constant rate. The tails will likely stay thin.
- **(b)** one Poisson rate per half-hour period, 16 rates fitted by maximum likelihood. The data support this form, and the change would touch only `Input models` item 1.

Tell me which, and I will make the change next round.

Files: `spec/round4.md`, with the description, changes and open questions. `log.md` and `conversation.md` are updated. I added one script this round, `tmp/round4_checks.py`. I did not open any builder code.

DESCRIPTION READY: round 4