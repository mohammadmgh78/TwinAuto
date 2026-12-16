Round 1 is written and the builder's System description is updated. The decision maker was unavailable, so I followed their standing note: I chose what the data support and logged it. I didn't ask any questions.

**What the description says**

- **Logic:** 7-customer capacity counting both servers, with arrivals at 7 balking. Server 1 takes the head of the queue. Server 2 starts only with at least 5 waiting, checked when its service ends and when a customer joins, and takes the tail. Service is non-preemptive. Outputs `y1`, `y2` and `n_balk` are defined over the window.
- **Arrivals:** Poisson, with one rate per half-hour period, the same on every day, balks included. The recorded arrival times support this: per-period counts show variance/mean near 1, and within-period arrival times are consistent with uniform.
- **Service:** lognormal, the same for both servers and all periods. Exponential (p≈1e-242), gamma (p≈0.002) and Weibull (p≈2e-12) are rejected on the recorded service requirements, while lognormal fits (KS p≈0.27). The description also says how to draw the remaining service of a customer already in service.

**Decisions I made that the documents don't cover**

1. **Order at the same instant:** departures first, then the server dispatch rules, then arrivals one at a time. This is my choice, and the validation team should test it.
2. **Start of a simulation:** the same three steps are applied to the given state at `t_start`.
3. **Balking and checks:** a balking customer causes no Server 2 check.

**Open point**

Daily arrival totals are a little more variable than per-period Poisson predicts (p≈0.08). I didn't model a day effect. If a validation report shows the arrival level differs by day, that is the first thing to revisit.

**Files**

- `spec/round1.md`: the description, the changes from the documents, and the open questions.
- `log.md`: each decision with its source and confidence.
- `conversation.md`: the round-1 decisions taken under the decision maker's note.
- `builder/CLAUDE.md`: only the text of the `## System description` section changed. I checked that the section matches the spec text and that the headings are intact.

I didn't use `events.csv` to infer any logic, as the collector rules require, so the logic is unverified against the data until the validation report arrives.

DESCRIPTION READY: round 1