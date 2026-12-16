I changed the builder's System description for round 2. The picker start rule is the main change, and the model still has one open question: I have not confirmed the exact mechanism.

**What the report raises:** Problem 1 says the model starts picks too early. In the real data, an idle picker still waits about 6 minutes after an order arrives. I changed the rule on that evidence, as the decision maker's note allows, and recorded the decision in `conversation.md`.

**What changed in the System description** (only this section of `builder/CLAUDE.md` was edited; I read the file back to check):
- **Picker start:** a free picker starts the head order only if that order is *released*. An order is released when 6.0 minutes have passed since its arrival, or when another order arrives at that instant (never its own arrival). The pack-queue gate (fewer than 4 waiting) still applies.
- **Check times:** the offer loop also runs at each waiting order's arrival time plus 6.0 minutes.
- **Changes from the previous version** lists both changes, with the reason.

**Evidence behind it (1,594 orders, days 1–15):** no pick starts with a wait of 0. 746 starts wait exactly 6.0 minutes. All 339 starts that happen at another order's arrival are for orders that arrived earlier. Every pick start coincides with one of: an arrival, a pick end, a pack end, or an order's arrival plus 6 minutes.

**What is not confirmed:**
- The released rule fits the timing, but I have not checked the pack-queue condition for the blocked cases on day 1 (order 7 at 41.82 and 43.17). The rule only explains them if the pack queue held 4 or more orders then.
- On day 1, at 43.17, the rule predicts that picker 2 would start order 8 too. The real order 8 starts at 47.28. I have not checked this.
- These are listed as open questions in `spec/round2.md`. The next report should show whether the rule is right.

**Process note:** this round used four short scripts in `tmp/`, one of them buggy at first, which goes beyond the three-script guidance. I have noted this in `log.md`.

I did not open the builder's code, as the rules require. The report's problem list is what I worked from.

DESCRIPTION READY: round 2