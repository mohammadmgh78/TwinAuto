Round 5 is written to the builder's `## System description` section. The section matches `spec/round5.md`, and the headings are intact.

**Why the model has not changed:** the round 4 report says the outputs are identical to round 3. My round 4 "Changes" line said the model was unchanged, so the builder correctly did not refit. The parameters have not been re-estimated since round 3. That is my error. The congestion problem has now gone through three rounds without a rebuild.

**What round 5 changes:**
- **Refit required:** the "Changes" section now tells the builder to re-run `fit()` on the definitions in input models 1, 3 and 4 and save the result to `sim/params.json`.
- **Data sources named:** arrivals come from the `arrivals` lists in the period records. Service times come from the `service` field of the `starts` entries at the relevant server.
- **Checked against the data:** the history arrivals match the event log (979 and 979, same ids and classes), and the `service` field equals depart minus start. The consultation mean is 10.17 minutes overall and 11.41 on day 13, so the reviewer's 12-minute lead is not supported.
- **Not changed:** no rule or family changed, so the priority rule and the consultation fit stand.

**Still open:**
- **Congestion:** the description still does not explain the gap (model y1 ≥ 60 minutes in 0 of 2,400 periods, against 6 of 240 in the data). Whether the refit closes it is not yet known.
- **Data folder mismatch:** the reviewer reports that its `data/` has no `history.jsonl`, and that `fit.py` cannot find it. My `data/` has `history.jsonl`. Someone should confirm which folder the builder reads.
- **Decisions for the decision maker** (recorded in `conversation.md`): the 30-minute promotion for routine patients, which contradicts `user_prompt.md`; the consultation difference by class (urgent 14.1 minutes, routine 8.6); the "30 or more" versus "more than 30" tie; and the round 1 open questions.

**Process note:** this round used one analysis script, `tmp/source_check.py`, within the limit. The `tmp/` scripts from earlier rounds are above the limit, as recorded in `log.md`.

DESCRIPTION READY: round 5