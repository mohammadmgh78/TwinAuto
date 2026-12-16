Round 1 is done. The builder's System description is written, and the decision maker was unavailable, so I made every choice under their standing note and logged it.

**What I wrote**
- **Logic:** exactly as in `user_prompt.md`. The 8-customer cap with balking; Server 1 takes the longest-waiting customer whenever it is free; Server 2 starts only when it is free and at least 5 are waiting, and takes the most recent joiner; service is non-preemptive. The outputs `y1`, `y2` and `n_balk` are defined.
- **Input models:**
  - **Arrivals:** Poisson with a constant rate in each of the 16 periods, independent of system state. Balked customers count as arrivals.
  - **Service:** lognormal, one (μ, σ) pair pooled over all periods, the same for both servers. A customer already in service at the window start gets a remaining time drawn from the lognormal conditioned on exceeding its elapsed time.

**Decisions I made where the documents were silent**
- At the same instant, departures are processed before arrivals, and Server 1 before Server 2. This is a convention with low confidence, and it is listed as open.
- An arrival to an idle Server 1 starts there immediately.

**Evidence from the recorded inputs**
- Exponential service is clearly rejected (KS D=0.25). Lognormal fits best (KS p=0.27), and period means are flat.
- Arrival counts are close to Poisson. Daily totals vary a bit more (variance about 1.6× Poisson), which is not significant.
- The rescaled interarrival test is marginal (KS p≈0.009). This may reflect day-level rate variation, and it is an open question for validation.

**Files**
- `spec/round1.md`: the description, changes, and open questions.
- `log.md` and `conversation.md`: decisions with sources and confidence.
- Builder `CLAUDE.md`: only the `## System description` section changed, which I confirmed by comparing the rest of the file byte-for-byte with my copy. I kept the file's CRLF line endings.
- `tmp/`: the input analysis scripts and a copy of the builder file from before my edit.

I did not run any simulations or validation tests, and I did not look inside the builder's folder beyond its instruction file.

DESCRIPTION READY: round 1