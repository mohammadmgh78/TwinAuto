Round 1 is done. I wrote the System description into the builder's instruction file and verified that only that section changed.

**What the description says**
- **Logic** follows `documents/user_prompt.md`: 2 servers, one queue, 7-customer capacity with balking, non-preemptive service, Server 1 takes the head of the queue, and Server 2 takes the tail only when at least 5 are waiting, checked when it becomes free and when a customer joins.
- **Outputs** `y1`, `y2`, `n_balk` are defined over a window, with `y1` NaN when nobody departs.
- **Arrivals:** Poisson with one rate per half-hour period. Per-period counts have variance/mean near 1, and within-period gaps are consistent with exponential.
- **Service:** one pooled lognormal with no shift and no per-period variation. Exponential is clearly rejected (KS p ≈ 0). The lognormal fits (KS p ≈ 0.27), and the period-to-period variation is consistent with noise (χ² p ≈ 0.72).
- **Customers already in service:** their remaining time is drawn from the lognormal conditioned on exceeding the elapsed time, since the lognormal is not memoryless.

**Choices I made that the documents do not settle**
- **Order of simultaneous events:** departures, then the arrival, then the Server 1 check, then the Server 2 check. This only matters for exact ties. The decision maker's note said not to wait, so I have not confirmed it.
- **Service pooled over periods:** the data support this, but it is still a choice.

**Files**
- `builder/CLAUDE.md`: only the `## System description` body changed. Headings and their order are the same as before.
- `collector/spec/round1.md`: the description, the changes from the documents, and the open questions.
- `collector/log.md` and `collector/conversation.md`: the decisions, their sources and confidence, and the two open questions for the decision maker.
- `collector/tmp/`: the analysis scripts. These used only recorded arrival and service times. No logic was reconstructed from the event log.

No validation report exists yet, so the logic has not been checked against the history.

DESCRIPTION READY: round 1