Round 1 is written. The builder's System description is replaced and I checked that nothing else in its file changed.

**What the description says**
- **Queue logic:** taken as written. An agent that frees up takes the longest-waiting Standard customer if it has waited at least 5 minutes; otherwise the most recently called Premium customer; otherwise the longest-waiting Standard customer. An arriving customer starts service at once on the lowest-numbered idle agent.
- **Arrivals:** a Poisson process per type, with a rate constant within each half-hour period and the same on every day. The rate is fitted as the pooled count divided by days × 30 minutes. The data fit this: the per-period variance-to-mean ratio is about 1, arrivals are uniform within periods, and inter-arrival CV is about 1.
- **Service times:** exponential, with one rate shared by both types, all agents, all periods and all days. The rate is fitted as 1 / mean. Customers already in service at the start of a window get a fresh exponential remaining time.
- **Equal-time order (my choice):** departures before arrivals, and Premium before Standard. The documents are silent on this.

**Main decision: service times**
The documents name the exponential, so I kept it. The data do not fit it. The 4,574 recorded service requirements have CV 0.50, where an exponential has CV 1. The 10% quantile is 1.48 minutes, against 0.32 for an exponential. A gamma fit (shape about 4.7) is much better, though a KS test rejects it too. The rules allow changing a named family only on a validation report, and there is none yet. So this stays open for you. The options are to keep the exponential or change to a gamma/Erlang fitted by maximum likelihood.

**Files**
- `builder/CLAUDE.md`: the System description section only.
- `spec/round1.md`: the same text, plus changes from the previous round and open questions.
- `log.md` and `conversation.md`: decisions, sources and confidence, dated 2026-11-23.
- `tmp/`: the analysis scripts.

No questions went to you, since you were unavailable. Your standing note applied to the two decisions I took under it: keeping the exponential despite the data, and the same-instant order.

DESCRIPTION READY: round 1