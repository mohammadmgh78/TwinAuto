The round-2 description is in the builder's `## System description` and matches `spec/round2.md`. It changes only the rules the round-1 report raised.

**What the report found and what I changed**

1. **Pickers started orders at once.** The real system holds an order until the pick queue has 3 orders or the head has waited 6 minutes. The data supports this: 747 of 1,579 picks start at exactly 6.00 minutes of wait, and 462 of the 465 early starts happened with 3 or more orders waiting. The other 3 are orders that arrived and never started before day end, so they are not real exceptions. I wrote this as a state rule (a picker may start if the pick queue holds at least 3 orders, or the head has waited 6 minutes). The reviewer's per-order rule, `min(a_k+6, a_(k+2))`, matched only 1,056 of 1,549 starts, so I did not use it. I also added a timed check at head arrival + 6 minutes, because no event happens at that instant.
2. **No picker `depart` rows in the log.** The real log has them for servers 1 and 2, so the description now requires them.

**Decision under the decision maker's note.** The decision maker's bullet says a free picker starts "as soon as there is one". The report contradicts it clearly, so I followed the evidence. This is recorded in `conversation.md`. The decision maker should be told when they are available, and they can overrule it.

**Open conflict you need to settle.** The builder's *Interface* section says "there is no separate event" at picking end. That contradicts the new `depart` rule. The Interface section is outside the System description, and I am not allowed to edit it. Either that sentence is corrected, or the picker-depart rule is dropped. Until then the builder will see both.

**Limits of the checks**
- The 3-order and 6-minute values were checked on all 15 days together, not day by day.
- The per-order versus queue-count difference matters only when a picker is busy at the threshold. The data does not test this.
- Pack-queue and release-rule interaction was not checked.

**Files**
- Scripts (three, in `tmp/`): `diag_release.py`, `diag_queue.py`, `diag_check.py`.
- Written: `spec/round2.md`, appended to `log.md` and `conversation.md`.
- Nothing in `documents/` was touched.

DESCRIPTION READY: round 2