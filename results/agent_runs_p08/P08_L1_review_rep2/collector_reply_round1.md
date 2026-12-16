Round 1 is written. The builder's System description now follows `documents/user_prompt.md`, and I checked that only that section changed.

**What I wrote into `builder/CLAUDE.md` (System description section only):**
- **Logic:** three agents and one unlimited queue. An arriving customer starts at once with the lowest-numbered idle agent, otherwise joins the queue. Customers hang up when their patience runs out. Service is non-preemptive. When an agent frees up, the queue rules apply in order: a Standard customer who has waited at least 5 minutes, then the longest-waiting Premium, then the longest-waiting Standard.
- **Outputs:** `y1`–`y4` as defined in the builder's own file.
- **Input models:** Poisson arrivals per type and per half-hour period; one shared Weibull patience; one shared lognormal service time.

**Choices I made that the documents don't settle:**
- **Order at the same instant:** hang-ups first, then departures by agent number, then arrivals, with Premium before Standard at a tie. The description requires this, but the documents are silent. This is the least certain choice.
- **Conditioning for customers already in the system:** a waiting customer's patience is drawn conditioned on exceeding its wait so far, and an in-service customer's total service is drawn conditioned on exceeding its elapsed time. The fixed interface needs this, and it is standard practice.
- **5-minute threshold:** I read "at least 5 minutes" as wait ≥ 5.

**Files written:**
- `spec/round1.md`: the description, changes, and open questions.
- `log.md`: each decision with its source and my confidence.
- `conversation.md`: the decisions taken under the decision maker's note, plus three questions to ask them when available.
- `tmp/builder_CLAUDE_before_round1.md`: a backup of the builder file, kept for the diff check.

I did not open `data/`, as round 1 requires.

DESCRIPTION READY: round 1