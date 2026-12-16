Round 3 is ready. The round 2 report found one problem, and I changed the arrival model on its evidence. This contradicts something the decision maker wrote, so please check it.

**The problem:** the report says the model uses one constant arrival rate per class for the whole day, but the real calls vary strongly by half-hour period. I counted the real calls per period and class from `history.jsonl`. The totals are 187 calls in period 0 and 458 in period 11, and they match the report's table and the class totals (1,978 Premium, 3,151 Standard).

**What I changed in the System description:**
- Each class now has its own Poisson rate for each of the 16 periods, not one rate for the whole day.
- Each rate is fitted as the number of calls of that class arriving in that period, divided by (15 days × 30 minutes). Balked calls are included.
- The arrivals of the period being simulated are drawn at that period's rate, from `t_start` to the end of the period. Arrivals at or after `t_stop` are not processed, as for every other event.
- The `### Changes from the previous version` subsection now lists only this change. I removed the round 2 line, since the builder already implemented it.
- Nothing else changed. I checked by diff against a saved copy: the prefix, the suffix and the line endings are unchanged.

**Conflict with the decision maker:** `documents/user_prompt.md` point 1 says each class's rate is the same all day. Under `decision_maker_note.md` I followed the evidence and recorded this in `conversation.md`. If the decision maker disagrees, the arrivals section can go back to one rate per class.

**Decisions and open points:**
- With 15 days, each class-period count is small (61 to 202 calls), so the per-period rates are noisy. I did not smooth them. The decision maker may want that.
- The builder's Interface still says "`y4` over the window's length", which conflicts with the Outputs definition. It is outside my section, so I have not changed it. It is still open.
- The reviewer again says `history.jsonl` is missing from `data/`. It is there.

The fitted rates per minute are in `tmp/r2_rates.txt`. The round 3 spec copy is in `spec/round3.md`, and the log and conversation are updated.

DESCRIPTION READY: round 3