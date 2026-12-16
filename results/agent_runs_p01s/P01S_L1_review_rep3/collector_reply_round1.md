Round 1 is written and the builder's System description is updated.

**What I wrote into the builder's System description**
- **Logic:** two servers, FCFS queue, capacity 8 (waiting plus in service), balking when full, non-preemptive service. Server 1 takes the head of the queue whenever it is idle. Server 2 starts one customer only when it is idle and at least 5 are waiting. Each start rule is checked at the times the documents name.
- **Order of simultaneous events:** departures first (Server 1, then Server 2), then arrivals. The documents are silent on this, so I chose it.
- **Outputs:** definitions of `y1`, `y2` and `n_balk` over a window.
- **Input models:**
  - Arrivals: Poisson with one constant rate per half-hour period, the same on every day, counting balked customers.
  - Service: one lognormal distribution for both servers, not varying by period.
  - Remaining service of a customer already in service: a lognormal draw conditional on the elapsed service.

**Why these families:** arrival times are uniform within each period (KS p from 0.09 to 0.99 across the 16 periods), and per-period count variance is close to the mean. Among the service candidates, the lognormal fits best (KS p about 0.27). Gamma, Weibull, exponential and uniform are all rejected, and the service distribution shows no clear change over the day.

**Process:** the decision maker was unavailable, so I asked no questions and recorded the decisions in `conversation.md` as taken under their standing note. I did not reconstruct any logic from `events.csv`. The logic is the documented rules and is not yet checked against the event log. Validation will test it.

**Checks:** I diffed the builder's `CLAUDE.md` against a pre-edit copy. The only change is the replaced System description body. Headings, rules, data, outputs, interface and "How you will work" are unchanged. I then deleted the temporary copy.

**Files:**
- `spec/round1.md`: the description, changes from the documents, and open questions.
- `log.md`: sources and confidence for each decision.
- `conversation.md`: decisions taken under the note.
- `tmp/`: analysis scripts.

**Open questions for the decision maker** (also in `spec/round1.md`):
1. Confirm the order of simultaneous events.
2. Confirm that Server 2's threshold is "at least 5 waiting", not "more than 5".
3. Confirm that the arrival rate is the same on every day.

DESCRIPTION READY: round 1