Round 4 is ready and the builder's description is updated. The changes are limited to the System description section.

**Round 3 report, problem 1 (Technician 3 share): partly changed.**
- **Changed:** type-B repairs done by Technician 3 now have their own lognormal (class B3). Type-B repairs by Technician 3 have median 15.2 minutes against 11.1 for Technician 2 (KS p ≈ 5e-10). The gap holds in both halves of the day. Types A and C show no difference between technicians. This contradicts "the same for every technician" in `user_prompt.md` for type B, so I followed the evidence under the decision maker's note.
- **Not changed:** Technician 3 is idle while a job it can repair waits, in 142 short episodes (about 328 minutes over 15 days, median 1.65 minutes). The mechanism is unknown, and I can't write a rule without inventing a break model. This needs the decision maker's answer: can Technician 3 be unavailable, or is it a dispatch delay? My rough estimate is that these episodes are too small to explain the 5-point share gap by themselves. The builder's run will show how much class B3 closes.

**Round 3 report, problem 2 (`fit.py` reads `history.jsonl`): clarified, not resolved.** This is the third report with this problem. The reviewer's copy of `data/` lacks `history.jsonl`, but ours has it. `events.csv` has no job-type field, so a fit from `events.csv` alone cannot give per-type parameters. The description now says explicitly that the fit needs `history.jsonl`. **Please confirm that the builder's `data/` contains `history.jsonl`.** I can't see the builder's folder.

**Files**
- `spec/round4.md`
- `log.md` and `conversation.md`: round 4 entries, including the decision taken under the note and the open question on Technician 3.

DESCRIPTION READY: round 4