Round 1 is ready. The System description is written into the builder's `CLAUDE.md`, and the decision maker's note said not to wait for answers, so I finished the round without them.

**What I wrote**
- **Logic:** three agents and one unlimited queue, with no abandonment. Calls arrive from two independent Poisson processes. A call takes the lowest-numbered free agent, otherwise it queues. When an agent frees up with customers waiting, the three rules from `user_prompt.md` apply in order. The Standard threshold is "at least 5 minutes", measured from call time to the instant the agent frees up. Outputs `y1` and `y2` are defined as mean start-of-service waits per period.
- **Input models:** Premium and Standard calls are Poisson with a separate rate per type and per period (16 periods). Service times are one lognormal shared by both types and all agents. For a customer already in service with unknown total, I specified the lognormal conditioned on exceeding its elapsed service time.
- **Builder file:** only the `## System description` section changed. I checked that the bytes before and after the section are identical and that the headings are unchanged.

**Choices I made that the documents don't settle** (all listed as open questions):
1. At the same instant, completions are processed before calls. This matters when a freed agent and an arriving call coincide.
2. Simultaneous completions are processed in agent-number order.
3. The lognormal parameters are the same in every period.
4. The 5-minute wait is measured at the instant the agent frees up.

I also added the conditioned-lognormal rule for customers already in service. The documents don't describe it, but the builder needs it to simulate a state with an unknown total.

**Not done:** I did not open `data/`, as round 1 requires. No validation report exists yet, so nothing was diagnosed.

**Files:**
- `spec/round1.md`: the description, changes from the documents, and open questions
- `log.md`: each decision with its source and confidence
- `conversation.md`: the five open questions, recorded as unanswered
- `tmp/splice_round1.py`: the script that wrote the section into the builder file

DESCRIPTION READY: round 1