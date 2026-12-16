Round 1 is written. The description is in `builder/CLAUDE.md` under `## System description`, and I checked that only that section changed.

**What I wrote (copied from `user_prompt.md`):**
- **Logic:** three technicians with T1 = A, C; T2 = B, C; T3 = A, B, C. One unlimited queue, no breaks, no interruptions. Dispatch runs whenever a job arrives or a repair finishes, offering work to T1, then T2, then T3. A free technician takes the longest-waiting type-C job it can repair, otherwise the longest-waiting job it can repair. Outputs y1 to y4 are defined as in the interface.
- **Input models:** Poisson arrivals with one rate per half-hour period; job type A, B, C at 1/3 each; one lognormal repair-time family per job type, shared by all technicians.
- **Changes from the previous version:** `None (first version)`.

**Choices I made that the documents do not settle:**
- **Simultaneous events:** completions are processed before arrivals, by server number and then job id. This only matters at ties, which are measure-zero for continuous times.
- **"Waited longest":** taken as earliest arrival time, ties by lower id.
- **Remaining service of a job already in repair:** a draw from its type's lognormal conditioned on exceeding the elapsed time. This follows from the lognormal family.

I did not open anything in `data/`, as round 1 requires. The decision maker was unavailable, so I recorded the standing instructions in `conversation.md` and asked no questions. Files written: `spec/round1.md`, `log.md`, `conversation.md`.

DESCRIPTION READY: round 1