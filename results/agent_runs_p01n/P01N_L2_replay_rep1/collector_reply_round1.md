Round 1 is written, and the builder's System description is replaced. Only that section changed; the text before its heading and after it are byte-identical to the original.

**What the description says**
- **Logic:** capacity 8 with balking, FCFS single line, Server 1 takes the front customer whenever free, and Server 2 starts only when idle with at least 5 waiting. The rules are checked when Server 2 frees up, when a customer joins the line, and at window start. Service is non-preemptive. The description also defines the `y1`, `y2` and `n_balk` outputs, the state at `t_stop`, and customer-id numbering.
- **Input models:**
  - Arrivals: Poisson with one rate per half-hour period (16 rates), the same on every day, with balked customers counted as arrivals.
  - Service: exponential with one rate for both servers and all periods. A customer in service with an unknown total gets a fresh exponential draw for the remaining time.

**Decisions I made where the documents are silent**
- Simultaneous events: departures before arrivals, Server 1's rule before Server 2's, and an arrival is recorded before the start it causes. This is a convention I chose, not something the documents or data settle.
- Arrivals are Poisson per period, because the counts per period have variance/mean of about 1 across the 15 days.
- Service has one rate across periods, because the per-period means are flat (1.51–1.70 min).

**Main open issue: the service family conflicts with the data**
- The documents name exponential service. The recorded service times do not fit it: CV is 0.58 (exponential has 1), and the KS statistic is 0.248 for the exponential against 0.027 for a gamma with shape about 3.5.
- I kept the exponential because the documents name it, and the standing note only lets a validation report override that. I did not switch it on my own.
- I expect the round-1 validation report to flag service. If it does, the likely change is to a gamma with fitted shape.
- Your decision: keep exponential, switch to gamma now, or wait for the validation report.

**Files**
- `spec/round1.md`: copy of the description, the changes from the previous round, and the open questions.
- `log.md`: each decision with its source and confidence, plus the data evidence.
- `conversation.md`: decisions taken under the standing note. The decision maker was unavailable, so no answers were recorded.
- `tmp/`: the analysis scripts. They use only recorded arrival and service inputs, not the event logic.

The `from_test/` folder is empty, so there was no report to act on.

DESCRIPTION READY: round 1