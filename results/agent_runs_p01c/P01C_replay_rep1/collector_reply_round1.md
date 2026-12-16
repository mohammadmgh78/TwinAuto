I've written the round 1 System description into the builder's `CLAUDE.md` and checked it against a backup taken before the edit: only the `## System description` section changed. Nothing has been validated yet, because this is the first round and there is no validation report.

**Logic.** This comes from `user_prompt.md`, with gaps filled where the documents say nothing:
- Two servers share one first-come-first-served queue, with at most 8 customers in the system. An arriving customer who finds 8 already there leaves immediately and does not return.
- Service is non-preemptive.
- Server 1 takes the front customer whenever it is free. It checks when a customer arrives and when it finishes a service.
- Server 2 starts only when at least 5 customers are waiting, not counting those in service. It checks when it finishes a service and when a customer arrives. At an arrival, Server 1's rule is applied first, and the new customer counts as waiting if Server 1 didn't take them.
- **My choice:** when things happen at the same moment, departures come first (Server 1, then Server 2), then arrivals in order. If both servers are idle, the new customer goes to Server 1.
- I also defined `y1`, `y2` and `n_balk`, and the day starts empty.

**Input models.** I chose these from the recorded arrival and service times:
- **Arrivals:** random (Poisson) arrivals with a fixed rate within each half-hour period, giving 16 rates shared by all days. Per-period counts vary about as much as Poisson predicts (variance-to-mean ratio 1.02), and arrival times are spread evenly within each period (KS p = 0.09).
- **Service times:** one lognormal distribution for both servers and all periods. Lognormal fits (KS p = 0.27), while gamma, Weibull and exponential are rejected. I found no difference between periods (p = 0.54) or between servers (p = 0.17).
- **Customer already in service:** their total time is drawn from the lognormal, conditioned on being longer than the time already served.

**Open points for the first report:**
- Whether the Server 2 threshold of 5 and its checking moments are still correct. You warned parts of the prompt may be out of date.
- Whether the capacity of 8 is still correct.
- Whether arrival rates differ between days. Daily totals vary a bit more than Poisson predicts (p ≈ 0.08, not significant); I'll revisit this only if the arrival test fails.

You weren't available, so I asked no questions. `conversation.md` records the choices I made under your standing note. Sources and confidence for each decision are in `log.md`; the round copy is in `spec/round1.md`.

DESCRIPTION READY: round 1