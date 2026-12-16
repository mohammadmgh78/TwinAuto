Round 3 is prepared. The round 2 report found that Technician 3 takes 28.7% of repairs in the model against 25.0% in the real log. The report did not find the cause, but it pointed to the repair-time model.

**What the data shows:** type B repairs done by Technician 3 take longer and vary more than those done by Technician 2. The median is 15.2 minutes against 11.1, and the difference is strong (KS p ≈ 5e-10) and appears on most days. Types A and C show no difference between technicians. Each group fits a lognormal well.

**What I changed in `builder/CLAUDE.md`, System description only:**
- **Input model 3:** type B repaired by Technician 3 gets its own lognormal, fitted only to Technician 3's type B repairs. Type B repaired by Technician 2 is fitted only to Technician 2's. Types A and C are unchanged.
- **Logic, Repair time:** the sentence "the same for every technician" is replaced, because it now contradicts item 3.
- **Input model 4:** the remaining-service draw uses the lognormal for the job's type and the server it is in.
- **Changes subsection:** a line for each change, next to the round 2 queue line.

**Decision under the decision maker's note:** `user_prompt.md` says repair times are the same for every technician. The evidence contradicts that for type B, so I followed the data and recorded it in `conversation.md`. If the decision maker rules otherwise, the change is reverted.

**Not verified:** I have not confirmed that this change alone closes the 3-point share gap. That will show in the round 3 report after the builder refits. If the gap remains, the open question is whether the slower type B repairs depend on queue length rather than on the technician.

I did not change the dispatch rule, which the round 2 report found correct. Type C is also unchanged: the Technician 3 sample is small (33 repairs) and the difference is not significant.

Files written: `spec/round3.md`, plus new entries in `log.md` and `conversation.md`.

DESCRIPTION READY: round 3