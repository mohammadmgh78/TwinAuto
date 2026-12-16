Round 3 is a no-change round. The description stays as in round 2, and the builder's file still matches it.

- **Logic:** zero mismatches in admission, Server 1, Server 2, the queue discipline, timing and bookkeeping. The round 2 fixes (threshold 3, head of the queue for Server 2) held in every checked step.
- **Input models:** nothing rejected. All p-values are 0.62 or 1.000, and mean PIT is between 0.47 and 0.50.
- **Replay errors:** 1,801 steps fail with "input state has total < elapsed". This is the same count as in round 1. It looks like a floating-point problem at recorded departures. On day 1 period 0 at 2.321, customer 0 has elapsed time equal to its total, but rounding makes elapsed slightly larger. The builder should treat a remaining time at or below zero (within rounding) as a departure at that instant, which the interface already specifies. These steps are not checked, so the logic is verified on 7,251 of 9,052 steps. The builder needs to fix this, which is outside my folder.

I recorded the decision in `log.md`, `conversation.md` and `spec/round3.md`, with the error as an open question.

NO CHANGE