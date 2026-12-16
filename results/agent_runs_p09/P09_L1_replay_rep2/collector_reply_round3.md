Round 3 is written. Part 1 is clean, and the only failing output in Part 2 has a clear cause in the service model.

**What the report showed**
- Part 1 (logic): no mismatches in any component. The round 2 rule for Agent 3's 10-minute idle period now matches every recorded state.
- Part 2 (input models): y2, the share of calls started by Agent 3, fails when service times are simulated (W 0.20 and 0.23 against 0.04 allowed, Holm p 0.003). Its mean PIT of 0.27 to 0.30 means the model gives Agent 3 too large a share. With service times recorded and arrivals simulated, y2 passes. The other outputs pass.

**What the data shows**
- Agent 3's calls take about twice as long as Agents 1 and 2's (log-mean 1.690 against 0.99). The spread is the same (log-sd about 0.48 for all three).
- Agents 1 and 2 are the same distribution (KS p = 0.77).
- The difference is not explained by the wait of the call or by the period.

**What I changed in the System description**
- Agents 1 and 2 share one lognormal service distribution. Agent 3 has his own lognormal distribution. The family stays lognormal.
- The draw for a call already in service uses the distribution of the agent serving it.
- Logic and the arrival model are unchanged.

This overrules the documents' statement that service times are the same for all agents. Following the standing note, I recorded it in `conversation.md` as a decision taken under the note, with the evidence.

**Files**
- `collector/spec/round3.md`: the description, the changes and the open questions.
- The builder's `## System description` section now holds the round 3 text. I checked that nothing else in its instruction file changed.
- `collector/log.md` and `collector/conversation.md` hold the evidence and the decision record.
- `collector/tmp/r3_service.py` and `tmp/r3_service2.py` are the analysis scripts.

**Open points**
- I have not checked whether Agent 3's spread differs from the others' in the exact sense the builder needs. The log-sd values agree to about two decimals.
- The exact 10-minute idle value is still only bracketed by the data (9.72 to 10.02 minutes).
- Part 2 needs re-running after the builder rebuilds, to confirm the y2 fix.

DESCRIPTION READY: round 3