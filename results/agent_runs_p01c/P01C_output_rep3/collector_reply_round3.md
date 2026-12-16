For round 3, Server 2 now steps in when **at least 3** customers are waiting (round 2: 4; your document: 5). Nothing else changed.

**What the round-2 report showed**
- The model still fails every test (all adjusted p-values 0.003), but it improved on round 1 everywhere:

  | Output (all inputs simulated) | W, round 1 | W, round 2 | Mean PIT, round 1 | Mean PIT, round 2 |
  |---|---|---|---|---|
  | y1, time in system | 0.196 | 0.145 | 0.30 | 0.35 |
  | y2, Server 2 busy | 0.143 | 0.088 | 0.64 | 0.59 |

- The errors still point the same way: the model's customers stay too long and Server 2 is too idle. About 83% of the error is still attributed to the help desk's rules.
- There is again no step-by-step replay (Part 1), so no state-by-state evidence or example events.

**Why I chose this change**
- Moving from 5 to 4 improved every measure, so taking the same step again is what the evidence supports. I took the decision under your note.
- I'm fairly confident the real threshold is below 4; the value 3 itself is a low-confidence guess.
- Arrival and service-time models are unchanged; their share of the error is still small.

The builder's file changed in that one line only. The decision is recorded in `spec/round3.md`, `log.md` and `conversation.md`.

**Plan for round 4**
- If the errors flip (model gives too little time in system and too much Server 2 work), the real threshold is between 3 and 4, or something else is involved.
- If the errors keep the same direction, I'll go to 2.
- If lowering the threshold stops helping, Server 2 is probably triggered by something else. Only you or a step-by-step replay can settle that.

When you're available: at how many waiting customers does Server 2 actually step in? Is there another trigger, such as the number of customers in the desk or how long someone has waited?

DESCRIPTION READY: round 3