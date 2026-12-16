Round 1 is written. The System description is in the builder's `CLAUDE.md`, and the spec copy matches it exactly. Nothing else in that file changed.

**Decisions**
- **Logic** follows `user_prompt.md`: lowest-numbered idle agent on arrival, the three agent-free rules with the 5-minute threshold (inclusive), non-preemptive service. Outputs `y1`/`y2` are the mean wait of customers starting service in the window, or NaN if none.
- **Same-instant order (my choice, not in the documents):** departures first, in agent order, then arrivals, with Premium first among simultaneous arrivals.
- **Arrivals:** independent Poisson processes per type, with one rate per half-hour period. The data are consistent with this: per-period count variance/mean is 0.6–1.6, and within-period arrival times look uniform.
- **Service:** one exponential rate for all types, agents, periods and days, fitted by maximum likelihood. A customer already in service gets a fresh exponential remaining time.

**Open conflict: service times are not exponential in the data.** The documents say exponential. The 4,574 recorded service requirements have a coefficient of variation of 0.50 (exponential is 1.0), and a KS test against the fitted exponential gives p ≈ 0. The decision maker was unavailable and their note says to follow validation reports rather than raw data, and there is no report yet. So I kept exponential and flagged it in `spec/round1.md` and `conversation.md`. If the first validation report contradicts it, I will change the family on that evidence.

**Files**
- `spec/round1.md`: the description, changes from the documents, and open questions.
- `log.md`: each decision with its source and evidence.
- `conversation.md`: the decision maker's note, the open question, and the same-instant assumption.
- `tmp/analyse_inputs.py`: the input analysis script.

The only file I read in the builder folder was `CLAUDE.md`, and I backed it up in `tmp/` before editing.

DESCRIPTION READY: round 1