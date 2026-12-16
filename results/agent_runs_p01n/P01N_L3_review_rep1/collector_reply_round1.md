Round 1 is written. The builder's System description is in place, and only that section changed.

**Main decisions**
- **Logic:** taken from `user_prompt.md`. Server 1 takes the front customer when idle. Server 2 takes the front customer only when at least 5 are waiting, checked when it completes a service and when a customer joins the queue. Balking happens when 6 or more are in the system.
- **Same-instant order:** completions before arrivals, Server 1 before Server 2. The documents are silent on this.
- **Arrivals:** Poisson with one constant rate per half-hour period, shared by all days. The documents name no family. The per-period counts and within-period gaps fit this well, and the period means range from 7.9 to 34.3 arrivals.
- **Service:** one exponential rate for all periods. The likelihood-ratio test for a common rate gives p = 0.998.

**Conflicts with the documents (kept as written, since there is no validation report and the decision maker is away)**
1. **Capacity:** 10 of 240 period-start states hold 7 or 8 customers, with both servers busy and 5 or 6 waiting. That contradicts the stated limit of 6 in the system.
2. **Service family:** the recorded service times have CV 0.58 and skewness 1.76. An exponential has CV 1, so the data clearly do not fit it. The documents say to use it, so I kept it.

Both are recorded as open questions with options in `spec/round1.md` and `conversation.md`. They are the first things to check when the decision maker returns, and the validation team may flag them.

**Files**
- `builder/CLAUDE.md`: System description section replaced. A diff against a saved baseline confirmed the rest of the file is unchanged.
- `spec/round1.md`: copy of the description, changes, and open questions.
- `log.md`: each decision with its source and confidence.
- `conversation.md`: open questions and decisions taken under the standing note.
- `tmp/`: the analysis scripts and the baseline copy.

I did not open the builder's `sim/`, `data/` or `tmp/`, and I did not reconstruct logic from the event log.

DESCRIPTION READY: round 1