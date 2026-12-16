Round 2 is ready. The round 1 report found one problem, and I made the description state its rule explicitly.

**What the report says:** in the builder's model, an agent is never freed when its call ends. Its finished call is carried into the next period as busy, so after its first call each day the agent takes no more callers. The report traces this to the builder's code, not to the description. Everything else in the report was checked and found correct: arrivals, the balk thresholds, the priority rules, the service family and the conditional draw.

**What I changed:** the Service section of the builder's System description. The existing sentence ("its agent becomes free") is now three bullets:
- The call-end time is the start of service plus the service requirement, and the agent is free from that instant.
- A finished call is recorded once as a departure and is never carried as in service into a later event, into the state at `t_stop`, or into the next window.
- A call whose end time is at or after `t_stop` has not ended in the window, so it keeps its agent.

The `### Changes from the previous version` line describes this as a clarification of the existing rule. Nothing else changed. I checked with a diff against a saved copy: the heading, the rest of the file and the line endings are identical, and only the System description section differs.

**Data:** I did not analyse the data. The problem is in the builder's code, and the report establishes it from the code and the model's own event log.

**Things you should know:**
- **Builder needs to fix its code on rebuild.** The description now says the rule explicitly, but the builder must still change its agent-release and carry-over code to match.
- **Open conflict in the builder's Interface:** it says "`y4` over the window's length", which contradicts the Outputs definition (Standard balk share). That line is outside my section and I may not edit it. It is recorded as open in `conversation.md` for the decision maker.
- **Reviewer's report does not match my folder:** it says `data/` lacks `history.jsonl` and cites `data/outputs.csv` and a `model_results/` folder. My `data/` has `history.jsonl` and `events.csv` and no `outputs.csv`. I did not act on this, but the reviewer may have read a different copy.
- **Decision-maker note:** no decision maker statement was contradicted by the report, so nothing needed to be taken under the note.

Files: `spec/round2.md`, `log.md` and `conversation.md` are updated. The before-edit copy of the builder file is in `tmp/`.

DESCRIPTION READY: round 2