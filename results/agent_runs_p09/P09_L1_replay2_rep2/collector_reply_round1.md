Round 1 is written. The builder's System description now holds the logic and input models copied from your documents, and nothing else in its instruction file was changed. I did not open `data/`, as round 1 requires.

**What I wrote, from `documents/user_prompt.md`:**
- **Arrivals:** Poisson process with a separate rate for each of the 16 half-hour periods.
- **Service:** one lognormal distribution shared by all three agents.
- **Queue:** first come, first served, no limit, no hang-ups.
- **Agents 1 and 2:** always on the phones.
- **Agent 3:** joins when a call arrives and leaves 4 or more callers waiting, and takes the longest-waiting caller. When a completion finds nobody waiting, he goes back to the back office at once.
- **Assignment:** an arriving caller starts with the lowest-numbered free agent on the phones. A finishing Agent 1 or 2 takes the longest-waiting caller.
- **Outputs:** y1 to y4 as defined in the builder's Outputs section.

**Where your documents were silent, I made a choice (open questions):**
1. **Same instant:** completions are processed before arrivals.
2. **Agent 3's threshold:** checked only when a call arrives, not after a completion. I read "when a call arrives" as exclusive.
3. **Remaining service** of a call already in service, when its total is unknown: drawn from the lognormal conditioned to exceed the time already served. The builder needs some rule here, and a lognormal is not memoryless, so this is my choice rather than something from your documents.

Under your note I did not wait for answers. If you disagree with any of these three, tell me and I will change the description in round 2.

Files written: `spec/round1.md` (the description copy, changes and open questions), `log.md` (sources and confidence for each decision), and `conversation.md`.

DESCRIPTION READY: round 1