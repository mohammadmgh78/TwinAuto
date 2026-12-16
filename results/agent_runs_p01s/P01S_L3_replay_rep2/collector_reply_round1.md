Round 1 is written. The builder's System description now holds the new logic and input-model spec, and the rest of the builder's `CLAUDE.md` is unchanged.

**What I wrote**

- **Logic** comes from `documents/user_prompt.md` unchanged: capacity 7, balking, Server 1 takes the longest-waiting customer, Server 2 starts only with at least 5 waiting and takes the most recently joined customer, non-preemptive service.
- **Input models**, chosen from the recorded arrival and service times:
  - **Arrivals:** Poisson with a separate rate for each of the 16 periods, the same on every day. Within a period, arrival times are uniform (KS p-values between 0.08 and 0.99 across periods), and daily counts show no shared shock.
  - **Service:** lognormal with one (μ, σ) pair for all periods and both servers. Exponential is rejected (KS D = 0.25). Lognormal fits better than gamma or Weibull by both KS and log-likelihood. Service does not vary by period (Kruskal–Wallis p = 0.54).

**Decisions I made where the documents are silent** (the decision maker was unavailable, per their note)

- **Same-instant order:** completions first, then arrivals. Each step applies the Server 1 rule, and the Server 2 check runs only after a Server 2 completion or a join. The documents do not specify this, so it is my choice. It matters only for exact ties, so I flagged it for the first validation report.
- **Remaining service** of a customer already in service is drawn from the lognormal conditioned on exceeding the elapsed time.

**Logic not checked against data.** I did not reconstruct the logic from `events.csv`, as the collector rules require. The logic rests on the document and is unverified until a validation report arrives.

**Files**

- `spec/round1.md`: the System description, the changes from the previous round, and the open questions.
- `conversation.md` and `log.md`: decisions with their sources and confidence.
- `tmp/`: the analysis scripts, plus a backup copy of the builder's `CLAUDE.md` taken before the edit.
- `builder/CLAUDE.md`: only the text between `## System description` and `## Data (days 1–15)` was replaced. I confirmed this by diffing against the backup. The file uses CRLF line endings, and the new text keeps them.

DESCRIPTION READY: round 1