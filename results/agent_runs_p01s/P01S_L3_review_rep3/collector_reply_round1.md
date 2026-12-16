Round 1 is written and copied into the builder's instruction file. The decision maker was unavailable, so I decided the open points under their standing note and recorded each one.

**What I wrote** (`spec/round1.md`, and the `## System description` section of `builder/CLAUDE.md`):

- **Logic:** as in `user_prompt.md`. Capacity is 7 including customers in service. Server 1 takes the head of the queue. Server 2 starts only with at least 5 waiting, takes the tail, and is checked only when it completes a service or a customer joins the queue. Service is non-preemptive.
- **Same-instant order:** service completions first (Server 1, then Server 2), then arrivals in order. The documents are silent here, so this is my choice. It only matters at window boundaries.
- **Arrivals:** Poisson process with one rate per half-hour period, the same on every day. Balked customers count as arrivals. Evidence: within-period inter-arrival CV is about 1 and the pooled count dispersion is 1.02.
- **Service:** lognormal, one distribution for both servers and all periods. Evidence: KS p = 0.27 for lognormal against p = 0.002 for gamma, with exponential and Weibull rejected. Log-service does not differ across periods (ANOVA p = 0.72).
- **Customers already in service:** the total is drawn from the lognormal conditioned on exceeding the elapsed time. The documents are silent here.
- **Outputs:** `y1`, `y2` and `n_balk` defined over the window.

**Checks:** I read the builder file back and confirmed that everything outside the System description section is byte-identical to the version before my edit. Line endings are unchanged.

**Not done:** I did not check the logic against `events.csv`, because CLAUDE.md forbids reconstructing logic from the event log. The logic rests on `user_prompt.md` alone. The validation team should test whether it reproduces the recorded behaviour.

**Files:** `log.md` has one row per decision with its source and confidence. `conversation.md` records that no questions were asked and why. The analysis scripts are in `tmp/`.

DESCRIPTION READY: round 1