Round 1 is written. The builder's System description is replaced, and I checked that nothing else in its instruction file changed. The decision maker was unavailable, so I followed their note: I took decisions where the documents were silent and recorded them in `conversation.md`.

**What the description specifies**

- **Logic:** capacity of 8 in the system, with balking at 8. Server 1 takes the longest-waiting customer whenever it is free. Server 2 starts only when at least 5 are waiting and takes the most recently joined customer. Service is non-preemptive. The output definitions for `y1`, `y2` and `n_balk` are included.
- **Arrivals:** a Poisson process with one rate per half-hour period (16 rates), the same on every day. Counts include balked arrivals.
- **Service:** a lognormal distribution shared by both servers and all periods. For a customer already in service at `t_start` with unknown total, the remaining time is drawn from the lognormal conditioned on exceeding the elapsed service.

**Evidence for the input families**

- Arrivals: count variance/mean is 0.4–1.5 in every period, and within-period gaps are consistent with exponential (KS p 0.25–1.00).
- Service: over 4,471 requirements, lognormal has KS p = 0.27 and the lowest AIC. Gamma (p = 0.002), Weibull and exponential are rejected. Mean service shows no clear pattern by period.
- The stated capacity of 8 matches the data: the largest number in the system at any period start is exactly 8. Nothing in the data contradicted the documents.

**Decisions where the documents are silent**

- **Same-instant ordering:** departures are processed before arrivals at the same instant, and the Server 1 start check runs before Server 2's after each event. The recorded times are continuous, so the data cannot settle this. It is a convention, and it is listed as an open question in case a validation report cites a tie.
- The Server 2 count includes the customer who has just joined the queue.

**Files**

- `spec/round1.md`: the description copy (checked identical to the builder's section), the changes from the previous round, and open questions.
- `log.md`: each decision with its source, evidence and confidence.
- `conversation.md`: the decisions taken under the note.
- `tmp/`: the analysis scripts.

DESCRIPTION READY: round 1