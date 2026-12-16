Round 1 is ready. I wrote the System description from `user_prompt.md` into the builder's instruction file, and no validation report exists yet.

**What I wrote**
- **Logic:** one FCFS queue with no limit and no abandonment. Agents 1 and 2 always answer the phones. Agent 3 joins only when a caller arrives and leaves 4 or more waiting, and returns to the back office as soon as a service ends with nobody waiting.
- **Input models:** a Poisson arrival process with one constant rate per period (16 periods), and one lognormal service distribution shared by all agents and periods.
- **Outputs:** y1 to y4 defined as the builder's data section describes them.

**Where I went beyond the documents**
- Agent 3 is available at once when he joins the phones (no back-office delay).
- At the same instant, service ends are processed before arrivals.
- Each day starts with an empty queue, Agents 1 and 2 free, and Agent 3 in the back office.
- For a call already in service, the remaining time is drawn from the lognormal conditioned to exceed the time already served. The builder needs a rule for this and the documents give none.
- y1 to y3 are NaN when no call starts service in the window. This is unverified, since I did not open the data.

**Files**
- `C:\TwinAutoRuns\P09_L1_replay_rep2\builder\CLAUDE.md`: only the `## System description` body changed. I checked that the heading and everything before and after it are byte-identical, and that the file still uses CRLF.
- `collector/spec/round1.md`: the description, the changes from the previous round, and the open questions.
- `collector/log.md` and `collector/conversation.md`: each decision with its source and my confidence, and the decision-maker note I followed.
- `collector/tmp/apply_round1.py`: the script that wrote the section.

I did not open `data/`. I asked the decision maker nothing this round, because their note says they are unavailable. The four open questions are recorded for them to answer later.

DESCRIPTION READY: round 1