Round 1 is written. The builder's System description is replaced, and only that section changed.

**What I wrote into the builder's System description**
- **Logic:** two servers, one first-come-first-served queue, capacity 8 in the system, and balking when 8 are present. Server 1 takes the head of the queue whenever it is free. Server 2 starts the head only if at least 5 are waiting, checked when it becomes free and after each customer joins the queue. Service is non-preemptive.
- **Processing order at equal times:** departures first (Server 1 before Server 2), then arrivals, with the dispatch rule after each change.
- **Window and state rules:** events at `t_start` are processed, and events at `t_stop` are not. Remaining service for a customer already in service is drawn from the exponential.
- **Outputs:** definitions of `y1`, `y2` and `n_balk`, plus the recording and end-state rules.
- **Input models:**
  - Arrivals: Poisson with one rate per half-hour period, fitted by count over exposure, balked arrivals included.
  - Service: one exponential rate for both servers and all periods, fitted by maximum likelihood.

**Decisions I made where the documents were silent**
- The arrival family. The documents say only "at random" and that the rate changes over the day. The recorded arrival times support Poisson with per-period rates: daily count dispersion is near 1, arrival times are uniform within periods, and gaps are exponential.
- A single service rate across periods. The per-period means differ by about their sampling error.
- The order of dispatch at the window edges and at equal times.

**Open question for you: the service family**
The documents name the exponential, and I kept it. The recorded service times do not fit it: their coefficient of variation is 0.58 against 1.0 for an exponential, and the KS test rejects it strongly. A gamma with shape about 3.5 fits better. I did not change the family because the decision maker's note asks to follow evidence only when a validation report contradicts the documents, and no report exists yet. Should service stay exponential?

**Files**
- `spec/round1.md`: the description, the changes, and the open questions.
- `log.md` and `conversation.md`: each decision with its source and evidence.
- `tmp/`: the analysis scripts.

I read the builder's `CLAUDE.md` and nothing else in the builder folder. Nothing was built or validated.

DESCRIPTION READY: round 1