Round 2 is ready. I rewrote the System description in the builder's `CLAUDE.md` and changed nothing else in that file. I also checked the event log against both report problems.

**What changed in the description**
- **Departure rule (report problem 1):** a job whose repair ends is recorded as departed. It is never put back in the queue, never offered again, and not carried into the state at `t_stop` or later periods. The round 1 text already said the job "leaves the shop when its repair ends", but the builder's code re-queued it anyway, so I stated the rule explicitly.
- **Window rule:** the state at `t_stop` holds only jobs still waiting or still in repair.
- **Arrival rate (report problem 2):** the rate for period p is the number of arrivals in that period over all days, divided by (number of days × 30 minutes).
- **Lognormal parameters (report problem 2):** μ_k and σ_k are the maximum-likelihood estimates from the service requirement of every started repair of type k.

**One deliberate departure from the report.** The report estimates service as depart minus start. In the data, 19 repairs are still in progress at the end of their day and have no depart event. Leaving them out would drop the longest repairs and bias μ_k downwards. I used the recorded service requirement for every started repair instead. For the 1,226 completed repairs this equals depart minus start to within 1e-6 minutes. This is a judgment beyond the report's wording, and it is logged as a question for the decision maker.

**Checks**
- Event log: 1,245 starts and 1,226 departs. No job has more than one start or more than one depart.
- The builder's `CLAUDE.md` diff shows changes only inside the System description section. Line endings (CRLF) are preserved.
- I did not open the builder's code, so the report's claims about the code come only from the report.
- The report says its `data/` folder has no `history.jsonl`. Our `data/` has both `history.jsonl` and `events.csv`, so this does not affect the description.

**Files**
- `spec/round2.md`: the description copy, with the changes and open questions.
- `log.md` and `conversation.md`: round 2 entries, including the decision taken under the decision maker's note.

DESCRIPTION READY: round 2