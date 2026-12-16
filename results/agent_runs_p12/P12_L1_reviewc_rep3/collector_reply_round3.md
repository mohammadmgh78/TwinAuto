Round 3 is written. The builder's System description now releases the pick queue when 3 or more orders are waiting, or when the head order has waited 6.0 minutes. The round 2 rule that any other order's arrival releases the queue is removed.

**What the round 2 report raises:** the model starts a waiting order at the next arrival of another order. The report says the real starts follow the 6-minute mark, and it gives a zero-wait start as an exception.

**What the data show (1,579 pick starts, days 1–15):**
- The report's zero-wait example is wrong. There are no zero-wait pick starts. Order 9 arrives at 43.17 and starts at 51.55, a wait of 8.37. The report confused order 7's start at 43.17 with order 9's arrival.
- Starts that coincide with another order's arrival are real. In the examples, order 7 starts when order 9 arrives, and order 8 starts when order 10 arrives. At those moments the pick queue holds 3 orders.
- Of the 463 starts with a wait under 6 minutes, 449 happen with 3 or more orders in the queue. The other 3 (on days 10, 11 and 15) have a queue of 1 or 2 and are not explained yet.

So the report is right that other arrivals alone are not the trigger, but the queue size at the arrival is what matters. The rule I wrote follows the data, not the report's wording.

**Changes:**
- The Picker bullet now requires the pick queue to be released (3 or more waiting, head included, or the head's 6-minute wait) before a picker can start. The pack-queue gate of fewer than 4 is unchanged.
- "Changes from the previous version" records the change and its reason.

**Open:** the 3 starts with a short queue and the 6-minute waits not caught by the rule. The next report should show whether the rule holds.

I used two scripts this round, within the three-script limit. Everything is recorded in `spec/round3.md`, `log.md` and `conversation.md`. I also noted the decision for the decision maker, who should be told when they are available.

DESCRIPTION READY: round 3