Round 1 description is written to the builder's `CLAUDE.md`, and the copy is in `spec/round1.md`. The decision maker was unavailable, so I followed `decision_maker_note.md` and asked no questions.

**One thing needs the decision maker's attention:** the documents say service times are exponential, but the data don't look exponential. Service requirements have CV 0.50 (exponential gives 1.00), the KS test against exponential gives p < 0.001, and the 5% quantile is 1.26 min against 0.15 min expected. A gamma fit gives shape about 4.7. I kept exponential because the documents name it and the collector rules allow a change only on a validation report. Round 1's validation report should show whether it causes problems. If the decision maker prefers a gamma or Erlang family, that is a one-line change.

**What the description says (the reading I took):**
- **Logic:** Standard customers are taken first if they have waited at least 5 minutes. Otherwise the Premium customer who called most recently goes. If no Premium is waiting, the longest-waiting Standard goes. Rules are checked only when an agent becomes free. An arriving customer takes the lowest-numbered idle agent, or joins the queue.
- **Input models:** Premium and Standard arrivals are independent Poisson processes with one rate per 30-minute period, the same on every day. Service is exponential with one rate for all agents, types and periods. A customer already in service gets a fresh exponential remaining time.
- **Outputs:** y1 and y2 are the mean waits of starts in the window, by type, and NaN if none start.

**Choices the documents left open:**
- At the same instant, departures are processed before arrivals. The event log shows a departure before a start at the same instant, which supports this.
- Times are in minutes.

**Checks on the data:** arrival counts per period have variance/mean near 1 across days, and arrival times within each period look uniform, which supports the Poisson choice. Mean service by period varies only from 2.83 to 3.13 minutes, so one rate is reasonable. I did not reconstruct any logic from the event log. I only looked up one simultaneous-event example and counted start events to confirm every period has both types starting service.

**Files:**
- `builder/CLAUDE.md`: only the `## System description` section changed. I checked the bytes outside it are identical and that no stray headings sit inside it.
- `collector/spec/round1.md`: the description, the changes list and open questions.
- `collector/log.md` and `collector/conversation.md`: the decisions, their sources and how sure I am.
- `collector/tmp/`: the analysis scripts.

I read the builder's `CLAUDE.md`, which the collector rules permit. I did not open anything else in the builder folder.

DESCRIPTION READY: round 1