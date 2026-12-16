For round 3 I changed one rule: **Server 2 now starts a customer when at least 3 are waiting, down from 4.** Only those two lines in the builder's file changed; I checked with a diff.

**What the round 2 report shows**
- Again, the report has only the statistical tests (Part 2), with no step-by-step logic check and no example events.
- All tests still reject the model, and the logic still accounts for about 83% of the error.
- Lowering the threshold from 5 to 4 moved the model the right way, but not far enough:

| Output | Round 1 mean PIT | Round 2 mean PIT |
|---|---|---|
| Server 2 busy fraction (y2) | 0.65–0.76 | 0.57–0.64 |
| Time in system (y1) | 0.22–0.29 | 0.27–0.35 |

  Both are still on the same side: Server 2 is too idle and customers stay too long. The gap for y2 (distance from uniform) roughly halved, from 0.147 to 0.066.
- Lowering the threshold one more step is the change consistent with this, so I went to 3.

**Recorded as a decision taken under your note.** This is a second departure from your "at least 5 waiting" rule, and it is in `conversation.md`. Everything else is unchanged, including the input models, since the report still puts most of the error on the logic.

**What to watch in the round 3 report**
- If Server 2's mean PIT drops below 0.5, threshold 3 overshoots and the true rule lies between 3 and 4, or is of another kind.
- Time in system is off by more than Server 2's busy time. If it stays too long once Server 2 fits, a second part of the logic may be wrong, such as the capacity of 8 or the queue order. Neither has been tested yet.

**Questions for when you're available**
- What is the real rule for when Server 2 steps in?
- Is the capacity of 8 still current?
- Could the validation team include the step-by-step logic check? It would settle the Server 2 rule directly instead of my lowering it one step per round.

The copy is in `spec/round3.md`, and the sources and confidence for each decision are in `log.md`.

DESCRIPTION READY: round 3