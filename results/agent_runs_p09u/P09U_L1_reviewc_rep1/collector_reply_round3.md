Round 3 is written, and the builder's System description is updated. The report found problems, so this is not a NO CHANGE round.

**What the round 2 report says:** Agent 3 takes about 813 starts per run against 496 real, and the excess is in calls taken straight from the queue. The reviewer could not pin the cause to one line.

**What I checked in the real log:**
- **The 10-minute length is supported.** All 484 real lone-arrival decisions match "less than 10 minutes": Agent 3 took the caller when the gap since its last call ended was at most 9.45 min, and refused from 10.03 min. A shorter length would not reproduce the real count of 110, so I did not narrow it.
- **A case the rule was too wide on.** My round 2 rule also let Agent 3 take the one caller left in the queue after Agent 1 or 2 started a call ahead of it. The real log has no such start (0 cases). I narrowed the rule so Agent 3 takes only an arrival that finds the queue empty.

**Other changes:**
- The window is defined exactly: free, and strictly less than 10 minutes after the end of its most recent call. Each call that ends on Agent 3 opens a window.
- At `t_start`, the window comes from the latest server-3 entry in `today['completions']`, and is closed if there is none.

**Verification:** only lines inside the System description changed in the builder's `CLAUDE.md`, and the headings are intact.

**Not resolved:** the narrowing may not remove the whole surplus. If the next report still shows about 800 Agent 3 starts, the cause is probably in how the model carries or applies the window, not in the description. I can't see the builder's code, so the next report will need to say which count is off.

**Open for the decision maker (recorded in `conversation.md`, decided under the note):** whether 10 minutes (strict) is right, and whether Agent 3 should take a caller who arrives to a queue of 2 or 3 inside its window. The real log shows no such start, and I did not count refusals.

Files: `spec/round3.md`, `log.md`, `conversation.md`, and `tmp/` (the analysis script and the splice script).

DESCRIPTION READY: round 3