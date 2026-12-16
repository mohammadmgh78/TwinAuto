Round 4 is ready. The report's one problem is that the Standard priority threshold is about 2 minutes, not 5. I checked that on all 15 days, and the evidence supports the change only partly.

**What the data show:**
- Of the 561 starts where a Standard caller was taken while a Premium caller was waiting, 392 had waited under 5 minutes. The smallest wait was 2.007 minutes. So 5 minutes is contradicted, and 2 minutes is the highest threshold with no violations among these starts.
- But 310 Premium starts happened while a Standard caller had waited 2 to 5 minutes. No single threshold explains both groups. Two minutes has the fewest violations, but it leaves those 310 unexplained.

**What I changed:** rule 1 in the Dispatch section now says 2 minutes instead of 5. Rules 2 and 3, the agent order, arrivals, service, balking and outputs are unchanged. I checked the edit by diff: only the rule 1 line and the Changes line differ, and the CRLF line endings are intact.

**Decision maker:** the 5-minute figure in `documents/user_prompt.md` is contradicted by the evidence, so I followed the evidence under `decision_maker_note.md` and recorded it in `conversation.md`. I'd like the decision maker to look at the 310 unexplained Premium starts. The rule that explains them may depend on something other than a single wait threshold, such as the number of waiting callers or the agents' state. I have not guessed one.

**Limits of this round:** I used the three scripts this round allows, so I did not test further explanations for the 310 cases. The spec copy is in `spec/round4.md`, and the log and conversation are updated.

**Still open:** the builder's Interface line about `y4` (`y4` "over the window's length") still conflicts with the Outputs definition. It is outside my section.

DESCRIPTION READY: round 4