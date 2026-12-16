Round 2 is written. The logic changed in two places, and the input models are unchanged.

**What changed**
- **Server 2 threshold:** it starts when at least **3** customers are waiting, counting the one that has just joined. The documents said 5. The round 1 report shows Server 2 never started at 0 to 2 waiting, and started every time at 3 waiting. The model stayed idle at 3 and 4.
- **Server 2 queue choice:** it takes the **head** of the queue, the customer who has waited longest, the same as Server 1. The documents said the most recent joiner (the tail). The report has 120 queue-discipline mismatches, all where the real system took the head. I checked the cited events. On day 1 period 3, at 3.419, Server 2 started customer 2 when customer 4 had just joined. On period 4, at 5.385, it started customer 3 with 5 waiting.

Both changes contradict `documents/user_prompt.md`. Under the decision maker's standing note I followed the evidence and recorded both decisions in `conversation.md`, so they can confirm or reverse them later.

**What did not change**
- Arrivals and service remain as in round 1. CLAUDE.md says to fix logic before judging the input models, and the round 1 importance scores put 0.90 to 0.93 on logic. The input-model rejections in Part 2 may disappear once the logic matches. I'll check that in the next round.
- The 1,801 "total < elapsed" errors look like how the builder reads state, not a logic question. I did not change the description for them.

**Files**
- `builder/CLAUDE.md`: a diff against the round 1 version shows only the two Server 2 bullets changed.
- `collector/spec/round2.md`, with the changes and open questions.
- `collector/log.md` and `collector/conversation.md`: updated with sources and certainty.

DESCRIPTION READY: round 2