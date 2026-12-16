Round 1 is written and in the builder's System description. The description keeps the service family exponential, but the recorded service times do not fit it, so I expect the first validation report to flag service.

**What I wrote**
- **Logic:** 2 servers, one FCFS queue, 6-customer cap with balking, Server 1 takes the next waiting customer when free, and Server 2 starts only when at least 5 are waiting. The check runs when Server 2 frees up and when a customer joins the queue. Service is non-preemptive. It also defines the same-instant event order, the treatment of customers in service at `t_start`, the event recording, and the outputs `y1`, `y2` and `n_balk`.
- **Input models:**
  - Arrivals are a nonhomogeneous Poisson process with one rate per half-hour period, estimated per period by maximum likelihood.
  - Service is one exponential rate for both servers, constant over the day.

**Data checks (`tmp/analyse_inputs.py`, `tmp/service_shape.py`)**
- **Arrivals:** inter-arrival times look exponential in every period (the KS test does not reject at 0.05 in any of the 16), and the per-day counts are roughly Poisson. This supports the Poisson choice.
- **Service:** the data do not look exponential. The CV is 0.58 (exponential gives 1.00), the KS test rejects an exponential fit (p ≈ 0), and a lognormal fits better (p ≈ 0.27). Mean service is stable over the day (1.51–1.70 min), so one rate is reasonable.

**Decisions and the standing note**
- The decision maker is unavailable. Under their note I kept the exponential, because the document names it and no validation report contradicts it yet. I recorded this as an open question.
- The event order at the same instant (completions at Server 1, then Server 2, then arrivals) is my choice, since the documents are silent.
- I assumed balked customers consume customer ids, as the interface implies.

**Files**
- Builder `CLAUDE.md`: only the System description section changed. I checked the bytes: the headings, the text before the section, and the text after it are identical to the pre-edit copy. Line endings are unchanged.
- `spec/round1.md`: the description, the changes, and the open questions. The description matches the builder file exactly.
- `log.md` and `conversation.md`: each decision with its source and confidence.

DESCRIPTION READY: round 1