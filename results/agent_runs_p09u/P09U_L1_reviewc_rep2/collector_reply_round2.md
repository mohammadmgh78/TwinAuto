Round 2 is ready. The round 1 report found one problem, and I fixed it in the builder's System description.

**The problem:** the round 1 model measured each caller's wait from the last service start instead of from the call. The report reproduces the reported y1 of 0.5827 for run 1, day 1, period 0 from that bug alone. Its other checks (Poisson arrivals, FCFS, lognormal service, dispatch order, Agent 3 rules, arrival and service counts) found no problem.

**What I changed in the description:**
- A caller's wait is its start-of-service time minus its arrival time. No event changes that time, including another caller starting service.
- Starting service does not change the arrival or queue-joining time of any caller still waiting.
- For a caller already waiting at `t_start`, the wait uses the state's `arr`, not `q`.

Everything else is the same as round 1. The prompt is unchanged and the report contradicts nothing in it, so the decision maker's note did not require a decision from them. I recorded the change in `conversation.md` as taken under that note.

**Checks:**
- I wrote the new text to `tmp/system_description_round2.md` and spliced it into the builder's `## System description` section with `tmp/splice_round2.py`.
- The script confirmed the current section matched round 1 before replacing it.
- It also confirmed that the text before and after the section is unchanged, and the file keeps its CRLF line endings. Three hunks changed, all inside the section. The pre-edit backup is `tmp/builder_CLAUDE_before_round2.md`.
- I did not open `data/`, because the report's evidence comes from the model's own run and needed no data query.

**Files:** `spec/round2.md` (description, changes, open questions), `log.md` and `conversation.md` (round 2 entries).

The open questions from round 1 are unchanged: the same-instant event order, the Agent 3 busy/free wording, the residual-service rule and the next-arrival draw. The decision maker has not confirmed any of them.

DESCRIPTION READY: round 2