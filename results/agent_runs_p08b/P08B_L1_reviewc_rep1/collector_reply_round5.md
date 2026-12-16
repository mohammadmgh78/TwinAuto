Round 5 is prepared. The description changed for both problems in the round 4 report, but the dispatch change is a data-fitted stopgap, not a known rule.

**Problem 1 (dispatch): changed, as a stopgap.** The data gives three firm facts:
- A Standard caller with a wait under 2 minutes is never started ahead of a waiting Premium caller.
- A Standard caller with a wait of 5 minutes or more is always started, and no Premium caller is ever started ahead of one.
- Between 2 and 5 minutes the choice is mixed. The Standard share rises with the number of Premium callers waiting: 0.36 with one, 0.66 with two, 0.77 with three, and about 0.98 with four or more.

No deterministic feature I tested separates the choices in that band. The best single feature gets 74%. So the description now says: under 2 minutes, Premium first; 5 minutes or more, Standard first; between 2 and 5 minutes, Standard first with a probability fitted by Premium-queue count (new input model 4). This matches the data but is not a mechanism. It also replaces the documented 5-minute rule in `user_prompt.md`, which I did under the decision maker note. The decision maker needs to confirm or overrule it.

**Problem 2 (service fit): reverted to history-based.** The events-based fit I wrote last round drops the 15 calls still in service at day end, and the reviewer says its time formula is wrong for its copy of `events.csv`. The fit is back to the `service` field in `history.jsonl`, which is uncensored. The reviewer says `history.jsonl` is not in `data/`, and their `events.csv` has no `period` column. My copy has both files, with `period`. I could not check which copy the builder sees.

**Process.** This round used three analysis runs, the last two from a single script file. All within the limit.

**Files.** The builder's description has the new dispatch rules, input model 4, the reverted fit, and a Changes section with this round's changes only. The diff against my pre-round-2 backup shows only those edits. `spec/round5.md`, `log.md` and `conversation.md` record the analysis and the decisions.

DESCRIPTION READY: round 5