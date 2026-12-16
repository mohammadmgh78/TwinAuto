Round 1 is written. I copied `documents/user_prompt.md` into the builder's System description and did not open `data/`.

**What I wrote into `builder/CLAUDE.md`**, under `## System description` only (verified by diff: nothing before the heading or from `## Data` on changed):
- **Logic:** one FCFS queue, no limit, no abandonment. Agents 1 and 2 always take calls. Agent 3 takes the head when 4 or more are waiting and it is free, and after finishing a call it takes the head if anyone waits, otherwise it goes to the back office. Dispatch runs in order 1, 2, 3 after every event. Also the outputs y1 to y4, defined over the window.
- **Input models:** arrivals are a Poisson process with one constant rate for the whole day. Service times are lognormal, one distribution for all agents. Each is given as a family only, with no parameter values.
- **Changes from the previous version:** `None (first version)`.

**Decisions the documents do not settle** (I made these; they are listed as open questions in `spec/round1.md`):
1. **Same-instant order.** Departures first (servers 1, 2, 3), then arrivals (by id), with dispatch after each event. Continuous draws make ties rare, but fixed arrivals can tie. This is my choice, not the decision maker's.
2. **Agent 3's mode.** "On the phones" is written as busy and "back office" as free. The rules imply this, but the prompt does not say it.
3. **Residual service.** A caller already in service at `t_start` gets a lognormal draw conditioned on exceeding the time already served. The prompt names only the family.
4. **Next arrival after `t_start`.** A fresh exponential draw, which is valid for a Poisson process.

Per the decision maker's note, I did not wait for answers. Items 1 and 2 are logged in `conversation.md` as my decisions, for the decision maker to confirm or overrule.

Files written: `spec/round1.md` (description copy, changes, open questions), `log.md` (decision table with sources and confidence), `conversation.md` (dated questions and decisions). Scratch scripts are in `tmp/`.

DESCRIPTION READY: round 1