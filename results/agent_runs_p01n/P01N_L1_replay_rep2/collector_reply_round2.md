Round 2 is written. The validation report had one clear logic problem, so I changed one rule and left the input models alone.

**What changed**
- **Server 2 threshold: 5 → 3 waiting customers.** In the round 1 report, Server 2 started a customer in every decision with 3 or 4 waiting (739 and 153 cases), and the model with threshold 5 missed all of them (892 mismatches). Server 2 never started with 0–2 waiting, and at 5 and 6 waiting both agree. I checked the example at day 1, period 3, t = 3.419 in `events.csv`: when customer 4 joins, 3 are waiting, and Server 2 starts customer 2.
- **Input models: no change.** Part 2 of the report mixes logic and input errors while Part 1 has mismatches, so its W values and mean PIT cannot yet tell us whether the Poisson arrivals or lognormal service are wrong. I'll re-read them after the logic comes back clean.

**Files**
- The builder's System description now says "at least 3 customers are waiting". The rest of the builder file is unchanged, and the line endings are preserved.
- `spec/round2.md` holds the description, the changes and the open questions. `log.md` and `conversation.md` record the decision, the evidence and the note under which it was taken.

**Open for the decision maker**
- The documents say 5 and the data say 3. Please confirm 3 when you are available. If you overrule it, I'll set it back to 5 and re-run validation.

DESCRIPTION READY: round 2