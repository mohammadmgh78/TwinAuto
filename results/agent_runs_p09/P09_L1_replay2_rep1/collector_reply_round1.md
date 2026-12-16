Round 1 is written. I copied `user_prompt.md` into the builder's System description, and filled the gaps the document leaves open with my own reading, which you should confirm.

**What I wrote**
- **Logic:** one unlimited FCFS queue with no hang-ups. Agents 1 and 2 always answer. The lowest-numbered free phone agent takes an arriving caller. Agent 3 joins the phones when an arrival leaves 4 or more waiting. He stays until a completion finds the queue empty, then returns to the back office. A finishing agent takes the head of the queue.
- **Input models:** Poisson arrivals with one rate per half-hour period, the same every day. One lognormal service distribution, pooled over agents and periods.
- **Outputs:** y1 to y4 defined as in the builder's instructions.
- **Changes from the previous version:** `None (first version)`.

**Choices not in your document** (I made these, the decision maker's standing note says to proceed without them):
1. **Same-instant order:** completions are processed before arrivals.
2. **Agent 3 threshold:** the count of waiting callers includes the arriving caller if he queued, and is taken before Agent 3 takes anyone.
3. **Service parameters:** one lognormal parameter pair for all periods, not one per period.
4. **Residual service:** a call already in progress gets a lognormal draw conditioned on exceeding its elapsed time.

Agent 3 is on the phones exactly when he is serving a call. I derived this from your rules and did not add it as a separate choice.

**Files**
- `builder/CLAUDE.md`: only the `## System description` body was replaced. The headings and line endings are intact, checked by reading the headings back.
- `collector/spec/round1.md`: the description, changes and open questions.
- `collector/log.md` and `collector/conversation.md`: decisions, sources and confidence, dated 2026-11-26.

I did not open `data/` or any builder files other than the instruction file.

Open questions for you, all in the spec: the four choices above. Please confirm or overrule each.

DESCRIPTION READY: round 1