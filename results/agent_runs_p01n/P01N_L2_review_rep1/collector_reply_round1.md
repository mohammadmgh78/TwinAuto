Round 1 is written and the builder's System description is in place. The decision maker was unavailable, so I applied their standing note. There are no validation reports yet, so this is the first description.

**The description**
- **Logic:** two servers and one FCFS queue. Capacity is 8 including customers in service, and arrivals at 8 balk. Server 1 takes the front customer whenever it is free. Server 2 starts only when at least 5 are waiting, checked when it frees up and when a customer joins. Service is non-preemptive.
- **Outputs:** `y1`, `y2` and `n_balk` are defined over `[t_start, t_stop)`, with the event and end-state record format.
- **Input models:**
  - **Arrivals:** non-homogeneous Poisson, one constant rate per half-hour period, fitted as count ÷ (days × 30). The data support this: no day-to-day overdispersion (pooled p ≈ 0.41), and arrival offsets within a period are flat.
  - **Service:** exponential, one rate for the whole day. Service means do not vary by period (Kruskal p ≈ 0.54).
  - **Residual service** for a customer already in service with `total` `None`: an exponential draw at `t_start`, which follows from memorylessness.

**Choices I made where the documents are silent** (recorded in `log.md`)
- At equal times, departures are processed before arrivals, and Server 1 before Server 2.
- The dispatch step runs after every departure and every joining arrival, and once before the first event at `t_start`. In any consistent state this gives the same result as checking Server 2 only at its two trigger moments.

**Open issue: the service family conflicts with the data.** The documents name exponential, and I kept it as the rule requires. The recorded service times do not fit it: the coefficient of variation is 0.578 (exponential requires 1), and the KS test rejects it with p ≈ 1e-242. A gamma fit (shape 3.50) fits much better, with KS p ≈ 0.002. This is the first question for the decision maker. If they choose gamma or Erlang, the change goes into the Input models section. If the validation report rejects the exponential, I will change it on that evidence.

I also wrote `spec/round1.md` (the description, the changes, and the open questions), `log.md` and `conversation.md`. I checked that the builder's CLAUDE.md differs from the original only inside the System description section.

DESCRIPTION READY: round 1