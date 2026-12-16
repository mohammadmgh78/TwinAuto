Round 1 is written: the builder's System description is in place, and the round is logged in `spec/round1.md`, `log.md` and `conversation.md`. The decision maker was unavailable, so I followed their standing note and did not ask questions.

**What I wrote**
- **Logic:** taken from `user_prompt.md`. An arriving customer takes the lowest-numbered idle agent, otherwise queues. When an agent finishes and the queue is not empty, it takes: the Standard customer who has waited longest if that wait is at least 5 minutes; otherwise the most recently arrived Premium customer; otherwise the Standard customer who has waited longest.
- **Choices I made that the documents don't cover** (listed in `log.md` D6 for the decision maker to confirm or overrule):
  - the 5-minute check happens only when an agent finishes;
  - the finishing agent serves the next customer itself;
  - events at the same instant are processed as finishes (by agent number), then arrivals (Premium first);
  - ties are broken by customer id;
  - `y1` and `y2` are mean waits from arrival to start, over the window.
- **Input models:**
  - Premium and Standard arrivals are independent Poisson processes, with one rate per type per half-hour period, the same on every day. The data fit this: day-to-day count dispersion is about 1 for both types, and within-period gaps fit exponentials.
  - Service is exponential with one shared rate.
  - A customer already in service gets a fresh exponential remaining time.

**Open problem: the service times are not exponential.** The documents say exponential, and the rules say to keep a named family unless a validation report contradicts it, so I kept it. But the recorded service requirements (n = 4574) clearly disagree:
- the coefficient of variation is 0.50 (exponential is 1.0);
- the shortest is 0.42 minutes;
- the median is 2.68 minutes, against 2.08 for an exponential with the same mean;
- a Kolmogorov–Smirnov test rejects exponential (p ≈ 0), while a lognormal fits well (p = 0.97).

I'd expect the validation team to flag this, and I'll change the family if their report confirms it. This is the first thing to check with the decision maker.

**Not checked:** I did not verify the queue logic against `events.csv`. CLAUDE.md forbids reconstructing logic from the event log, so the 5-minute rule and the Premium rule are as the documents state them.

DESCRIPTION READY: round 1