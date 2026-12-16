Round 4 is prepared, but I did not follow the report's Problem 1. The description is unchanged from round 3.

**What the report asks for:** a Premium override ahead of dispatch rule 1, so a Premium caller who has waited about 8 minutes is taken first. The round 2 report asked for the same thing, and I rejected it then.

**Why I still don't adopt it:**
- **Start-level test:** on the 1,367 starts where both classes were waiting, an override at 8 minutes gives 347 disagreements with the recorded choices, against 309 without it. Capping the override so it applies only when the Standard wait is short gives no improvement.
- **Real starts:** of the 72 starts where a Premium caller had waited 8 minutes or more, 39 went to a Standard caller who had waited 2.1 minutes or more.
- **Tail evidence:** the report says the model has 7 period means of 8 minutes or more out of 2,400, and the real data has 0 out of 240. At the model's own rate, about 0.7 real periods would be expected to reach 8 minutes, so 0 is not evidence against the model.

**Decision and departure:** the decision maker's note says to follow the evidence, so I've taken the decision under that note and recorded it in `conversation.md`. This departs from the collector rule that a report with a problem must change the description. The builder's "Changes from the previous version" now says `None`, so the builder should change nothing.

**Still open:**
- Problem 4 from round 2 (`fit.py` reads `history.jsonl`, which the reviewer did not find in `data/`) is builder code. I have not touched it. My `data/` does contain `history.jsonl`, so the reviewer may have looked at a different copy.
- Whether the real centre has a Premium wait limit that the documents do not state. The start-level data do not show one. I've asked the decision maker in `conversation.md`.

Files: `spec/round4.md`, `log.md` and `conversation.md` are updated, and the builder's System description section was rewritten with the same text as round 3 plus the `None` change line.

DESCRIPTION READY: round 4