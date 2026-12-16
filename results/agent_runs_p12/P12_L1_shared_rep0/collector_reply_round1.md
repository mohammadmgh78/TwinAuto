Round 1 is written. The builder's System description now holds the logic and input models copied from `documents/user_prompt.md`, plus the few details the prompt leaves open.

**What I wrote into the builder's System description**
- **Logic:** Picker 1, Picker 2, then the packer, each offered work after every event and repeated until no one can start. A picker may start only while the pack queue holds fewer than 4 orders. Pick and pack queues are first come, first served. Picking and packing are never interrupted, and there is no limit on queue length.
- **Input models:**
  - Arrivals are Poisson with a separate rate for each of the 16 half-hour periods.
  - Order size is the empirical distribution of recorded sizes.
  - Pick times are one lognormal distribution for all pick times.
  - Pack times are one exponential distribution.
  - Each in-progress order gets its remaining time drawn from its family, conditioned on the elapsed time where that matters.
- **Outputs y1 to y4:** defined exactly as in the builder's instructions.
- **Changes from the previous version:** None (first version).

I changed only the `## System description` section of the builder's `CLAUDE.md`. Its headings are unchanged.

**Decisions I made that the prompt does not settle**
1. **Tie order at the same instant.** Picking ends first (server 1, then 2), then packing ends, then arrivals by id. This is my choice and has low confidence. It only matters when event times coincide.
2. **Order size pooled over all periods.** I read "the empirical distribution of the recorded order sizes" as one distribution. Medium confidence.
3. **Pick and pack times do not depend on order size or server.** I followed the prompt literally.

The decision maker was unavailable, so I did not ask. Decisions 1 to 3 are recorded as open questions in `spec/round1.md` for them to confirm or overrule. I did not open anything in `data/`.

Files written: `spec/round1.md`, `log.md`, `conversation.md`.

DESCRIPTION READY: round 1