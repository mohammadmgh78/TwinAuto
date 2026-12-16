For round 2 I made one change to the builder's System description: Server 2 now starts a customer when **at least 3** are waiting, not 5. Nothing else in the description changed, and I checked that nothing in the builder's file changed outside the `## System description` section.

**Why the threshold is now 3:** the round 1 report found 892 logic errors, all in Server 2's start rule.
- When Server 2 was idle with 3 waiting, the real Server 2 started a customer every time (739 of 739). With 4 waiting it did too (153 of 153).
- With 0–2 waiting it never started anyone (0 of 5,354).
- I looked up the examples the report cites in `events.csv`. At day 1, period 3, minute 3.42, customer 4 arrives, making 3 waiting, and Server 2 takes customer 2 from the front. At minute 5.32, Server 2 becomes free with 3 waiting and takes the front customer. So the rule fires both when a customer joins and when Server 2 becomes free, as before.

This contradicts your prompt (5 waiting). You weren't available, so I followed the evidence as your note allows and recorded the decision in `conversation.md`. It's listed there as a question for you to confirm.

**Kept as before:**
- Capacity of 8, first-come-first-served queue, Server 1's rule, the order for same-moment events, and how the model keeps track of the system: the report found no errors in any of these.
- The input models (random arrivals at a rate per half-hour, lognormal service times). This round's input tests can't judge them: they mostly reflect the logic error (logic share 0.92 for `y1` and 0.88 for `y2`). The model's error pattern fits Server 2 starting too late: it predicted too much time in the system and too little Server 2 busy time. I'll judge the input models on the round 2 report.

Details are in `spec/round2.md` and `log.md`.

DESCRIPTION READY: round 2