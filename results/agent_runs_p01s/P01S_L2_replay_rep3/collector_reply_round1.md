Round 1 is written: the System description is in the builder's instruction file, and the spec copy, log and conversation record are in the collector folder. No validation report exists yet, so nothing has been tested.

The decision maker was unavailable, so I followed their standing note: documents first, data where they are silent, and no waiting for answers.

**Logic (from `user_prompt.md`)**
- Two servers, one queue, shared capacity of 8 customers in the system. An arrival at 8 balks and never returns.
- Server 1 takes the head of the queue whenever it is idle.
- Server 2 starts only when at least 5 customers are waiting. It checks when it becomes free and when a customer joins, and then takes the most recently joined customer (the tail).

**Decisions I made where the documents are silent or ambiguous (open questions for the decision maker)**
1. **Server 2 threshold:** a customer who has just joined counts toward the 5. If that arrival brings the queue to 5 while Server 2 is idle, it is taken immediately.
2. **Same-instant order:** service completions are processed before arrivals at the same instant. This only matters for exact ties, such as states at `t_start`.

**Input models (from the recorded data, in `tmp/`)**
- **Arrivals:** Poisson with one constant rate per half-hour period. Within-period interarrivals fit exponential in all 16 periods (KS p-values 0.25 to 1.00). Per-period count dispersion is 0.40 to 1.52 over 15 days. Periods 6 and 15 are noticeably under-dispersed, which a validation report could challenge.
- **Service:** lognormal, one (μ, σ) for all periods and both servers. It beats gamma, Weibull and exponential on log-likelihood (KS p = 0.27). Period homogeneity is supported (Kruskal p = 0.54).
- **Residual service** for a customer already in service at `t_start`: the lognormal conditioned on exceeding the elapsed time. This is derived, not fitted to recorded residuals.

**Files**
- `builder/CLAUDE.md`: only the `## System description` section was replaced. A diff against the pre-change copy shows one hunk, in that section. The original copy is at `collector/tmp/builder_CLAUDE_before_round1.md`.
- `collector/spec/round1.md`: the description, changes and open questions.
- `collector/log.md` and `collector/conversation.md`: decisions with sources and certainty, and the record that no questions were asked.

Round 1 is complete. The builder can implement it now. The next validation report will show whether the Server 2 reading and the arrival dispersion hold.

DESCRIPTION READY: round 1