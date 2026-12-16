Round 1 is written and the description is in the builder's `CLAUDE.md`. The service family is the open problem: I kept the exponential because the documents require it, but the recorded service times don't fit it.

**What I wrote** (in `builder/CLAUDE.md`, System description section only; I checked that the rest of the file is byte-identical):
- **Logic:** 6 in the system, counting both servers; balking at 6. FCFS queue, non-preemptive. Server 1 starts whenever it is idle and a customer waits. Server 2 starts only when idle and at least 5 are waiting. Both are checked on a queue join and when a server frees. Output definitions for `y1`, `y2`, `n_balk`.
- **Arrivals:** Poisson, with one rate per half-hour period (16 rates, same every day). The documents don't name a family. The data support this: within-period interarrival CV is 0.87–1.11.
- **Service:** exponential, one rate for the whole day. The data show no difference between periods (Kruskal–Wallis p = 0.54). A customer in service at `t_start` with no given requirement gets a fresh exponential remainder, which is correct by memorylessness.

**Main open issue: service time is not exponential in the data.** Over 4,471 recorded requirements, the exponential KS statistic is D = 0.248, against D = 0.015 for a lognormal (mean 1.58 min, CV 0.58). The documents say "use an exponential," and the collector rules allow a change only on a validation report, so I kept it. Expect the validation team to reject this input model. If it does, I'll change the family from the report's evidence. The decision maker's note says not to wait, so I recorded this under their standing instructions in `conversation.md`.

**Other choices the documents left open** (logged in `log.md`):
- At one instant, departures are processed before arrivals, and Server 1 before Server 2 (low confidence, but continuous times make ties rare).
- Arrival rates are assumed to repeat across days.

**Files:**
- `spec/round1.md`: the description, changes from the documents, and open questions.
- `log.md`: each decision with its source and confidence.
- `conversation.md`: the note-based decisions and three questions for the decision maker.
- `tmp/`: the analysis scripts (`input_analysis.py`, `service_families.py`).

I did not read `events.csv` to infer any logic, and I did not run any simulator or validation statistics.

DESCRIPTION READY: round 1