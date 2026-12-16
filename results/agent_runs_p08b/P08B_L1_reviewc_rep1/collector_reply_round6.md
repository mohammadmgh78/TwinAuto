Round 6 is prepared. The dispatch rule changed again, on the choice data rather than the report's direction.

**Problem 1 (Standard tail): changed.** The report says the model serves Standard callers too rarely. Its own numbers say the opposite: the model's Standard waits are too short (12.8% of periods at 3 minutes or more, against 17.9% real), so the model serves Standard callers too readily. The random rule I added last round overshoots.

The real choices show a per-caller pattern. Among 88 Standard callers offered in the 2–5 minute band more than once, none was taken after being passed over. That fits a threshold per caller. The best uniform fit to those thresholds is [2, 5] minutes, which also matches the two firm facts (nothing taken under 2 minutes, always taken at 5 minutes or more). So the description now says:
- each Standard caller draws a patience `T`, uniform on [2, 5] minutes, when it joins the queue;
- the Standard caller at the head of the queue is taken when its wait reaches `T`, and otherwise the longest-waiting Premium caller is taken;
- the probabilities `p_j` are removed.

Two caveats. The uniform shape is only the best of the shapes I tried. And the Standard share across the band is flat (0.51–0.60), which a uniform patience does not obviously produce. The next report will show whether the Standard tail now matches.

**Problem 2 (fit reproducibility): not changed.** The report describes a `data/` folder with `events.csv` (no `period` column) and `outputs.csv`, and no `history.jsonl`. My `data/` has `history.jsonl` and `events.csv` with `period`, and the outputs are inside `history.jsonl`. I can't tell which copy the builder sees, so I have kept the description's history-based fits. Please check the builder's `data/` folder.

**Decision for you.** The new dispatch rule overrides your 5-minute rule in `user_prompt.md` (para 7 item 1). I made it under `decision_maker_note.md`, on the evidence. Please confirm or overrule it when you are back.

**Process.** This round used three analysis runs, within the limit. Records are in `spec/round6.md`, `log.md` and `conversation.md`.

DESCRIPTION READY: round 6