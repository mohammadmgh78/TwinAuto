Round 2 is prepared. The round 1 report raised one problem, and I changed the builder's System description to fix it.

**The problem:** after a repair finished, the simulated job was put back into the waiting queue and repaired again. Each job was served about 2.7 times on average, and the queue grew through the day. The real log is clean: 1,254 arrivals, 1,245 starts, 1,226 departures, and no job with more than one start or departure. I ran one short check of the event log to confirm this.

**What I changed:** the Queue paragraph in `builder/CLAUDE.md` now states that the queue holds only jobs that have arrived and not yet started repair, that a finished job leaves the shop and is never put back, and that each job starts at most once and departs at most once. The "Changes from the previous version" line records this. I read the section back and checked that only these two parts changed.

**Other decisions:**
- The description already said a job "leaves the shop when its repair ends", so this is a clarification of the existing rule, not a new rule. Under the decision maker's note, I recorded it in `conversation.md` as taken without an answer.
- I did not change the open questions (ties at the same instant, the meaning of "waited longest", rates varying within a period). The round 1 report does not raise them.
- The report could not check the fitted parameters in `params.json` against the raw log. It does not list that as a problem, so I did not act on it.

Files written: `spec/round2.md`, plus new entries in `log.md` and `conversation.md`.

DESCRIPTION READY: round 2