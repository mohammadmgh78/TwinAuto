Round 2 makes one change to the System description: Server 2's start threshold is now **3 waiting** instead of 5.

**Why:** the round 1 report found 892 logic mismatches, all of them Server 2 starting a customer where the model stayed idle.
- With 3 or 4 customers waiting, the real Server 2 started every time: 739 of 739 and 153 of 153.
- With 0–2 waiting, it never started (0 of 5,354).
- With 5 or more waiting, the model already matched.

I looked up the report's examples in `events.csv`, and they show the same thing. On day 1, period 3, at minute 3.42, customer 4 joins, making 3 waiting, and Server 2 starts customer 2 at once. At minute 5.32, Server 2 becomes free with 3 waiting and starts the next one. The wording now says that a customer who has just joined is counted.

Your `user_prompt.md` says 5. The report clearly contradicts that, so I made the change under your standing note and recorded it in `conversation.md` for you to confirm. Everything else in the logic had zero mismatches in round 1 and is unchanged.

**Input models: no change yet.** The statistical tests in round 1 were dominated by the logic error: it accounts for 93% of the problem in `y1` and 88% in `y2`. The direction of the errors also fits a threshold set too high: time in system was overpredicted and Server 2's busy time underpredicted. I'll judge the arrival and service models once the logic replay is clean.

I read the builder's file back after the edit, and only that one line of the System description changed. Records are in `spec/round2.md`, `log.md` and `conversation.md`.

DESCRIPTION READY: round 2