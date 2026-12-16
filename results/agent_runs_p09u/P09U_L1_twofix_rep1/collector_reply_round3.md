Round 3 is ready. The service input model changed, and the logic is unchanged.

**What changed in the builder's System description (`### Input models`, item 2):** Service times are now two lognormal distributions instead of one. Agent 3 has its own, and Agents 1 and 2 share one. The family is still lognormal, and there is no period grouping. The `### Changes from the previous version` section lists only this service change. I checked the builder file against a backup: the only differences are that paragraph and that line.

**Why:** The round 2 report rejects stage 2 in all three configurations, and service has the largest importance share (82.4%). In the data, Agent 3's service times are much longer than Agents 1 and 2's:
- Mean of log service: Agent 3 is 1.652 (n = 496), Agent 1 is 0.971 (n = 1849), Agent 2 is 0.974 (n = 1599). Agent 3 vs Agents 1 and 2 gives Welch p ≈ 3e-125.
- Spread is the same: Levene p = 0.74 for Agent 3 vs Agents 1 and 2.
- Agents 1 and 2 are indistinguishable: p = 0.85.
- Each group fits its lognormal: KS p = 0.38, 0.95 and 0.81 for Agents 1, 2 and 3.

**Decision you should know about:** Your prompt says one lognormal distribution for all agents. The report contradicts that, and under `decision_maker_note.md` I followed the evidence. I recorded it in `conversation.md` as taken under the note. You can overrule it when you are available, and I will revert the change in the builder's description.

**Not changed, and why:**
- **Arrivals:** Configuration 2 (arrivals only) is also rejected, with arrivals at 13.2% of the distance. The rules say to change only the input model the report points to, so I left arrivals alone. I'll look at them in round 4 if they are still flagged.
- **Period effect on service:** For Agents 1 and 2 it is weak (ANOVA p = 0.01), and the report does not point to it. It is in the open questions in `spec/round3.md`.
- **Logic:** The round 2 logic fixes (the 10-minute rule for Agent 3 while free and its roles) are kept as they are. I left them out of the Changes section so the builder does not apply them twice.

**Files:**
- `spec/round3.md`: the description copy, changes and open questions.
- `log.md` and `conversation.md`: the decisions and evidence.
- `tmp/svc_check_r3.py`, `tmp/svc_period_r3.py` and `tmp/write_spec_round3.py`: the analysis and copy scripts.
- `tmp/builder_CLAUDE_before_round3.md`: a backup of the builder file before the edit.

DESCRIPTION READY: round 3