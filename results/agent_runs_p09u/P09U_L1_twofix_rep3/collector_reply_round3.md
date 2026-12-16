Round 3 is prepared. The round 2 report passes the logic but rejects all three input configurations, and the data point to the service-time model as the cause.

**What the data show**
- Agent 3's service requirements are longer: log-mean 1.652, against 0.971 for Agent 1 and 0.974 for Agent 2. The log-sd is about 0.47 for all three, and there is no trend by period or day.
- The report agrees: service has an importance share of 82.4%, and the mean PIT of y2 (Agent 3's share of starts) is 0.28–0.29 in the configurations with simulated service. The model overpredicts Agent 3's share.

**What I changed** (only the System description section of `builder/CLAUDE.md`, verified after the write: CRLF kept, headings unchanged)
- **Service requirements (Input models, item 2):** one lognormal family, with one shared log-sd for all agents, one log-mean for servers 1 and 2 together, and one log-mean for server 3. No variation by period or day. Parameters are for the builder to fit.
- **Logic pointers:** the two places that draw service times now say "for server s" / "for the server it is on". The dispatch rules and outputs are unchanged.
- **Arrivals:** unchanged, since they are not the largest share.

I started from the builder's current text, not from `spec/round1.md`. The logic fixer had already changed dispatch rule 3 and the Agent 3 rule, and I kept those as they are.

**Decision under the decision maker's note:** `documents/user_prompt.md` says one lognormal for all agents. I overrode that on the data evidence, as the note allows. It is recorded in `conversation.md` for the decision maker to confirm or overrule. The data cannot tell an Agent 3 effect from a caller-type effect that goes with Agent 3; I modelled it as a server effect.

**Files**
- `spec/round3.md`: the description, the changes, and the open questions.
- `log.md` and `conversation.md`: the round 2 entries, with sources.
- `tmp/`: the analysis scripts and the splice script.

I did not use the round 1 splice script: it points at a different folder (`P09U_L1_shared_rep0`).

The Changes section lists only my changes. The logic fixer's round 2 changes are in the text but not listed there.

DESCRIPTION READY: round 3