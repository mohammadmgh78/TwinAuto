Round 1 is written, but the service-time family is in doubt: the documents say exponential and the data do not fit it. I kept exponential because the documents name it and no validation report exists yet.

**What I wrote to the builder's System description**
- **Logic:** Premium and Standard customers arrive independently into one unlimited queue served by three agents. An arriving customer takes the lowest-numbered idle agent, otherwise joins the queue. When an agent frees and the queue is not empty, it takes a Standard customer if the longest-waiting one has waited at least 5 minutes (t − arrival ≥ 5); otherwise the longest-waiting Premium; otherwise the longest-waiting Standard. The description also covers how customers already in the system at a window start are handled, and defines y1 and y2.
- **Input models:**
  - Premium and Standard arrivals are each a Poisson process with one constant rate per half-hour period (16 rates per type), the same on every day. The documents don't name a family; the data support Poisson.
  - Service is exponential with one rate for all agents, both types and all periods. The documents name the family; the data do not support it (see below).

**Service-time conflict (open)**
- Recorded service requirements (n = 4574) have CV 0.50 where exponential has CV 1. The exponential KS test gives p < 0.001 and a lognormal fits (p = 0.97).
- The decision maker was unavailable, and the decision maker's note says to write the description and finish the round. So I kept exponential and flagged it as Open question 1 in `spec/round1.md`, with a note to settle it from the next validation report or from the decision maker.

**Other choices I made (documents are silent)**
- Same-instant order: departures before arrivals, departures by agent number, Premium before Standard for simultaneous arrivals.
- Service rate constant over the day, since the data show no variation by period.
- No day-level effect on arrivals, since daily totals show no significant trend.

**Files**
- Builder file: I replaced only the `## System description` section. I checked that the text before and after it is byte-identical to the original and that line endings are unchanged. I read only that file in the builder folder.
- `spec/round1.md`: the description, changes from the previous round, and open questions.
- `log.md`: the source and confidence for each decision, with the data evidence.
- `conversation.md`: the open question and the decisions taken under the decision maker's note.
- `tmp/`: the analysis scripts.

The arrival analysis used `history.jsonl` and the service analysis used the `service` fields only; I did not use `events.csv` for logic.

DESCRIPTION READY: round 1