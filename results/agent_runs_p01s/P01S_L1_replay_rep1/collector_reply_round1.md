Round 1 is written. The builder's System description now contains the full logic and input models, and the spec copy matches it.

**What I wrote**

- **Logic** comes from `documents/user_prompt.md`. Two servers share one FCFS queue. Capacity is 8, counting waiting and in-service customers, and arrivals balk when it is full. Server 1 starts whenever it is free and a customer is waiting. Server 2 starts only when at least 5 are waiting, and then runs to completion. Both rules are checked when a customer joins the queue and when a server frees up.
- **Arrivals:** a Poisson process with one constant rate per half-hour period. The data support this: per-period count dispersion is about 1, interarrival gaps are exponential within each period (KS p 0.25 to 0.999), and times are uniform within each period.
- **Service:** lognormal, one distribution for all periods and both servers. Lognormal fits (KS p = 0.27). Gamma (p = 0.002), Weibull and exponential (p < 0.001) are rejected. Mean log-service varies only within sampling error across periods and days.
- **Remaining service** for a customer already in service at `t_start` is drawn from the lognormal, conditioned on exceeding the elapsed time.

**Decisions I made where the documents are silent** (the decision maker was unavailable, so I followed the standing note and logged each one in `log.md`):

1. At the same instant, Server 1's start check runs before Server 2's, with Server 2 seeing the reduced queue. This is the literal reading of "Server 1 takes the next waiting customer whenever it is free", but it is the choice most likely to be wrong. Server 2 would otherwise start when Server 1 finishes with exactly 5 waiting.
2. Departures are processed before arrivals at the same instant.
3. Balked arrivals take customer ids in arrival order.
4. Balking counts customers in service toward the 8.

The open questions are recorded in `spec/round1.md`. The first one is the one I would check.

**Mistake I made and fixed:** my first write of the builder file left a stray carriage return after the `## System description` heading. I removed that single byte. Everything outside the section body is otherwise unchanged. I then checked that the spec copy equals the builder's section, and that the heading and the next `## Data` heading are intact.

**Files**
- `spec/round1.md`: the description, changes from the previous round, and open questions.
- `log.md`, `conversation.md`: decisions with sources and confidence.
- `tmp/analyse_inputs.py`, `tmp/service_by_period.py`, `tmp/apply_spec.py`: the input analysis and the section-replacement script.

I did not use the event log for the logic, and there are no validation reports yet.

DESCRIPTION READY: round 1