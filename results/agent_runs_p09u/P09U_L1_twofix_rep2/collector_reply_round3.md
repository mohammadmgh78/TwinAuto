Round 3 is prepared. The builder's service input model is now split by agent group, and nothing else in the builder file changed.

**What the round 2 report shows**
- Stage 1 passes: 0 mismatches.
- Stage 2 rejects all three configurations. Service carries 82.4% of the importance share, so I changed the service input model.

**What the data shows (service only)**
- Agent 3's service times are longer than Agents 1 and 2's. Log-mean is 1.652 (n = 496) against 0.973 (n = 3448). Log-spread is similar (0.469 vs 0.478), and a lognormal fits both groups (KS p = 0.81 and 0.49).
- This contradicts the prompt's "same distribution for all agents". Under `decision_maker_note.md` I followed the evidence and recorded the decision in `conversation.md` for you to confirm.

**What I changed**
- **Builder description, Input models item 2:** two lognormals, fitted separately. Group A is servers 1 and 2, group B is server 3. Both are the same for all periods. Residual service at `t_start` uses the group of the server the caller is on.
- **Builder description, Changes from the previous version:** one line describing that change.
- The Logic section is untouched. It keeps the logic fixer's Agent 3 10-minute rule.
- I backed the file up first and checked the diff: only those two parts changed. The file is CRLF, and I kept that.

**Left alone, with reasons**
- **Arrivals:** configuration 2 (arrivals simulated, service recorded) is also rejected, but arrivals has only 13.2% of the importance share and the report does not point to it as the main cause. I did not change it. It may need work in round 4.
- **Period effect on service:** for servers 1 and 2 the log-mean varies by period (p = 0.01, range 0.89 to 1.05). That is small, so I did not add it.

**Files**
- `spec/round3.md`: copy of the description, changes, and open questions.
- `log.md`: decisions with their sources.
- `conversation.md`: the decision made under the standing note.
- `tmp/`: two analysis scripts (`svc_r2.py`, `svc_r2b.py`) plus the splice and spec-writing scripts. The splice and spec scripts are not analysis, but they bring the total to four scripts this round.

DESCRIPTION READY: round 3