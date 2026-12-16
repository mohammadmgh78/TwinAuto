Round 7 is written to the builder's `## System description` section, and the section matches `spec/round7.md`. The headings are intact.

**What I checked:** the report says the day effect runs the wrong way in the model. I checked the data first. Busy days carry the long doctor waits: the correlation between daily arrivals and periods with a wait of 30 minutes or more is 0.78, and days 10, 11 and 13 hold most of them. So the day effect's direction is right. The reversal must come from how the builder implements it or from its driver, which I cannot see from the collector's folder.

**What changed in the description:**
- **Counting `A` within a simulated day:** `A` counts the arrivals of the same day, including arrivals simulated earlier in that day. `today` is empty at the start of each simulated day and is extended by each simulated period before the next one is called.
- **Unchanged:** the form of the factor, `m = (A + 20) / (E + 20)`, and the constant 20.

I did not change the constant without evidence. It may be too weak, since the long waits sit on only three days.

**Not resolved:**
- **Congestion in aggregate** (the report's problem 2) is not addressed by a description change. The consultation fit reproduces the data's mean of 10.17 minutes, and the day-13 hand count of about 12 minutes is one day's sample.
- **Reversal:** until the builder and the reviewer check the implementation, I cannot confirm that this description change fixes it.

**Still open for the decision maker** (recorded in `conversation.md`): the day factor and its constant; the 30-minute priority rule, which contradicts `user_prompt.md`; the consultation difference by class (urgent 14.1 minutes, routine 8.6); the "30 or more" tie; the round 1 open questions; and which data folder the builder reads.

**Process note:** one analysis script this round, `tmp/day_effect_check.py`. The earlier rounds used more; that is recorded in `log.md`.

DESCRIPTION READY: round 7