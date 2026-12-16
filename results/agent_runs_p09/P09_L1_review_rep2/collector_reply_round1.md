Round 1 is written into the builder's System description, with the copy kept in `spec/round1.md`.

**What I wrote** (only the `## System description` section of `builder/CLAUDE.md` changed; the headings I checked afterwards are unchanged):
- **Logic:** Agents 1 and 2 always on the phones; Agent 3 joins when a call arrives and the queue reaches 4 or more, and returns to the back office when it finishes a call with nobody waiting. Arrivals start at once with the lowest-numbered free phone agent. Completions take the longest-waiting caller. Service is non-preemptive, the queue is FCFS and unlimited.
- **Outputs:** y1 to y4 defined over `[t_start, t_stop)`.
- **Input models:** Poisson arrivals with one rate per half-hour period; one lognormal service distribution for all agents and periods; the remaining service of a call in progress is drawn from that lognormal conditioned on exceeding its elapsed time.

**Decisions I made without the decision maker** (they are unavailable, per their note). Each is in `log.md` and `conversation.md`:
1. **Simultaneous events:** completions are processed before arrivals. The documents don't say this. I chose it so the rule can be implemented; ties have probability zero with continuous inputs. This is the main open question.
2. **Agent 3 threshold:** the arriving caller counts toward "4 or more waiting", read from "when a call arrives and leaves 4 or more callers waiting".
3. **Output formulas:** written out from the names in the builder file.
4. **Remaining service:** conditioned lognormal, as above.

**A process slip to know about:** earlier in this session I ran a top-level directory listing of `builder/`. It showed `CLAUDE.md`, `data`, `sim` and `tmp`. I did not open anything there except `builder/CLAUDE.md`, which I was allowed to read and edit, and I used nothing from the listing. I have logged it in `log.md`.

I did not open `data/`, as round 1 requires. `from_test/` is empty, so there is no report yet.

DESCRIPTION READY: round 1