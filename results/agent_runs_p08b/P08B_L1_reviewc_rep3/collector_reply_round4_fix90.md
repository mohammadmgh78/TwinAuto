You were right: the round 3 report still listed a problem, so the description had to change. I've now made the change, with one deviation from the report.

**What changed in the System description**

- **Dispatch rule 1 (new):** a Premium caller who has waited at least **12 minutes** is taken first, oldest Premium first. The former rules 1 to 3 are now rules 2 to 4, with the same thresholds: 2.1 minutes for the Standard caller, then the oldest Premium, then the oldest Standard.
- **"Changes from the previous version":** lists only this change, so the builder changes exactly that part.

**Why 12 minutes and not the report's 8**

- The report asks for an override at about 8 minutes, based on the event at 156.07. That event is misread: Standard caller 106 (waited 2.51 min) started at 156.059, before Premium caller 103 (waited 8.33 min) at 156.068.
- On the 1,367 starts where both classes were waiting, an 8-minute override gives 347 disagreements with the recorded choices, against 309 without it. A 12-minute override gives 309, so it adds no disagreement.
- The largest Premium wait that a Standard caller was started ahead of is 11.99 minutes. Twelve minutes is therefore the lowest threshold the start-level data allow.

**Limits of this change**

- The documents don't state a Premium override. I inferred it from the data, and the decision maker may overrule it. I recorded that in `conversation.md` and `log.md`.
- The report's tail evidence is weak: 0 of 240 real period means reach 8 minutes, against 7 of 2,400 in the model. At the model's own rate, about 0.7 real periods would be expected to reach 8 minutes. So the tail is not significant on its own.
- I haven't checked whether the change fixes the model's Premium waits. That needs the next round's model and report.
- The report's remaining item, `fit.py` reading `history.jsonl`, is builder code. The description can't change it, and I didn't touch the builder's code. My `data/` does contain `history.jsonl`, so the reviewer may have looked at a different copy.

Files: `spec/round4.md`, `log.md` and `conversation.md` are updated, and the builder's System description section has the new rule and its change line. My earlier round 4 entry said "no change"; the log now marks it superseded.

DESCRIPTION READY: round 4