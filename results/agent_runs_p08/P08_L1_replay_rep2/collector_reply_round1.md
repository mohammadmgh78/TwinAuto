Round 1 is written. The builder's System description now holds the logic and input models copied from `user_prompt.md`, plus the rules the documents leave implicit.

**What I wrote**
- **Logic:** three agents, one unlimited queue, and an arrival that starts at once with the lowest-numbered idle agent or joins the queue. Patience counts only while waiting. The choice rule is the one in the documents: a Standard customer who has waited at least 5 minutes goes first, then the longest-waiting Premium, then the longest-waiting Standard. Service is non-preemptive. The outputs y1 to y4 are defined as in the builder's Outputs section.
- **Input models:** Poisson arrivals per type with a constant rate per period, Weibull patience shared by both types, and lognormal service shared by all agents and types. Patience estimation accounts for censoring. Remaining patience and remaining service are drawn conditioned on the time already elapsed.

**Decisions I made that the documents don't settle**
- **Order at one instant:** hang-ups first, then completions in agent order, then arrivals with Premium before Standard at equal times. This is my choice and is the least certain part. Your note does not answer it, so it is marked medium confidence in `log.md`.
- **Censoring in patience estimation:** a customer who started service, or was still waiting at the end of the data, has patience known only to exceed its wait. This is a statistical fact, not a logic choice.

**Not done**
- I did not open `data/` or `from_test/`, as round 1 requires.
- No questions were answered. Your note said not to wait, so the open items are recorded in `conversation.md` for you to settle later.

**Files**
- Builder: `builder/CLAUDE.md`, System description section only. I checked that the headings and the sections after it are unchanged.
- Collector: `spec/round1.md` (the description copy, changes and open questions), `log.md` (ten logged decisions), `conversation.md` (round 1 entry).

DESCRIPTION READY: round 1