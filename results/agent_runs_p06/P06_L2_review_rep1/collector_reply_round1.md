Round 1 of the System description is written into the builder's `CLAUDE.md`. Only the `## System description` section changed: one placeholder line was replaced, and the rest of the file is untouched. The decision maker was unavailable, so I decided everything from the documents and the data, as their note asks.

**What the description specifies**
- **Logic:** three agents with lowest-numbered-idle-first assignment; a queue in arrival order. When an agent frees up, the rule order is:
  1. the longest-waiting Standard customer, if it has waited at least 5 minutes (inclusive);
  2. otherwise the longest-waiting Premium customer;
  3. otherwise the longest-waiting Standard customer.
- **Input models:**
  - Premium and Standard arrivals are independent Poisson processes, with a separate rate per half-hour period for each type.
  - Service times are one exponential distribution with a single rate shared by both types, all agents and all periods.
  - A customer already in service at a window start gets a fresh exponential remainder, which is valid because the exponential is memoryless.

**Decisions I made that the documents do not settle**
- **Same-instant order:** departures are processed before arrivals, and Premium arrivals before Standard ones. This is my choice, logged as R1-3.
- **Single service rate:** the data show no period effect on mean service time (2.84 to 3.13 min across periods, within noise). Premium and Standard means are 2.90 and 2.92 min. Logged as R1-4.
- **Arrival model:** the counts are consistent with Poisson, with variance/mean between 0.44 and 1.58 in every period. Logged as R1-1.

**Main risk: service shape.** The documents name an exponential, and I kept it because no validation report contradicts it. But the recorded service times have a coefficient of variation of 0.50, where an exponential has 1.0, and a KS test rejects the exponential strongly. I expect this to be the first thing a validation report contradicts. The decision maker should confirm the family, since the choice is theirs.

**Files**
- `spec/round1.md`: the description copy, plus the changes and open questions.
- `log.md`: entries R1-1 to R1-9, each with its source and confidence.
- `conversation.md`: the two open questions and the decisions taken under the decision maker's note. No questions were asked, since they were unavailable.
- `tmp/`: the analysis scripts.

I did not reconstruct logic from `events.csv`. I used it only to cross-check per-type service durations. There is no validation report yet, so no simulator run has been checked.

DESCRIPTION READY: round 1