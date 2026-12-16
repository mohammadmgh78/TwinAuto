Round 1 is written and copied to the builder. The System description matches `spec/round1.md` apart from blank lines.

Since the decision maker was unavailable, I followed `documents/decision_maker_note.md` and did not wait for answers. No validation report exists yet, and I did not open `data/`.

**What I wrote into the builder's System description** (only that section changed; the headings and everything else in the file are unchanged):
- **Logic:** three agents and one queue in arrival order. Premium and Standard calls are independent Poisson processes with a rate per type per period. Patience is drawn at the call, and a customer hangs up when its wait reaches it. Service is non-preemptive. A call with a free agent starts at once on the lowest-numbered free agent. A freed agent takes, in order: the Standard customer who has waited longest if that wait is at least 5 minutes; otherwise the Premium customer who has waited longest; otherwise the Standard customer who has waited longest.
- **Outputs:** `y1` to `y4` as the builder's instruction file defines them.
- **Input models:** Premium and Standard arrivals are Poisson with 16 rates each, the same on every day. Patience is one Weibull shared by both types. Service is one lognormal shared by both types and all agents. For customers already waiting or in service, the remaining patience or service is drawn from the same family conditioned on having survived so far.

**Gaps I filled, which the documents do not state:**
- **Simultaneous events:** I used completions, then hang-ups, then calls (Premium first). This is a provisional choice and the least certain part of the round.
- **Survival conditioning:** the conditional draw for customers already in the system is my reading of the families.
- **No period or day variation** for patience and service. The documents only say arrival rates vary by period.

These are listed as open questions in `spec/round1.md`, `log.md` and `conversation.md`, to ask the decision maker when they return.

Files written: `spec/round1.md`, `log.md`, `conversation.md`, and `tmp/` scratch files for the comparison. The builder's `CLAUDE.md` System description section was the only edit outside this folder.

DESCRIPTION READY: round 1