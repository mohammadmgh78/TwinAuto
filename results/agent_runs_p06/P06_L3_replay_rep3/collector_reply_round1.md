Round 1 is written. The builder's System description now contains the logic and the input models, and nothing else in the builder's `CLAUDE.md` changed.

**What the description says**
- **Queue and agents:** three agents and one unlimited queue. When an arrival finds an agent free, it starts at once on the lowest-numbered free agent; otherwise it joins the queue.
- **Choosing the next customer:** when an agent frees and the queue is non-empty, the agent takes the Standard customer who has waited longest if that wait is at least 5 minutes. Otherwise it takes the Premium customer who called most recently. If no Premium is waiting, it takes the longest-waiting Standard.
- **Same-instant order:** departures first (agents 1, 2, 3), then arrivals (Premium before Standard). This is my choice, not in the documents.
- **Outputs:** `y1` and `y2` are the mean wait of Premium and Standard customers who start service in the window, NaN if none.
- **Input models:** Premium and Standard arrivals are Poisson with a constant rate in each of the 16 periods, fitted as count divided by exposure. Service is exponential with one rate for the whole day, fitted by maximum likelihood. Remaining service for customers already in service is drawn fresh from the same exponential.

**Main issue: the service data do not look exponential.** The decision maker named an exponential, so I kept it, as the CLAUDE.md requires when no validation report contradicts it. But the recorded service times have a coefficient of variation of 0.50 (an exponential has 1.0). The smallest value is 0.42 minutes; an exponential with this mean would put about 13% of values below that. A KS test rejects the exponential (p ≈ 0). The round-1 builder will be tested against this family, so the validation report should show whether it fails. I recommend the decision maker review this first.

**Other choices where the documents are silent**
- The service rate is constant across the day, because the mean service stays near 3.0 minutes in every period.
- The arrival rates change by period, as the documents say; the within-period arrival times are consistent with uniform.

**Files**
- `builder/CLAUDE.md`: System description section only. The section headings and everything after them are unchanged.
- `spec/round1.md`: copy of the description, with the changes and open questions.
- `log.md`: each decision with its source and confidence, plus the service-time evidence.
- `conversation.md`: the three open questions, recorded as decided under the decision maker's standing note.

DESCRIPTION READY: round 1