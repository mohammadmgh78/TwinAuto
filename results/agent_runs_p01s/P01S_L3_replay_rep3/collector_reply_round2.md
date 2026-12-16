Round 2 is written and spliced into the builder's instruction file. The round-1 report showed logic mismatches, so I changed the logic to match the data and left the input models as they were.

**What changed, and why**
- **Capacity is 8, not 7.** Arrivals with 7 in the system were admitted every time (162 of 162), and arrivals with 8 were never admitted. Day 1 period 4 at t = 4.009 shows customer 7 admitted with 7 in the system, and at t = 4.083 customer 8 balks with 8.
- **Server 2 starts at 3 waiting, not 5.** It started every time it had 3 or 4 waiting, and never with 0–2. Day 1 period 3 at t = 3.419 shows Server 2 starting with 3 waiting after the join.
- **Server 2 takes the front of the queue, not the most recent joiner.** All 179 queue-discipline mismatches are Server 2 starts where the real system took the oldest waiting customer. Day 1 periods 3, 4 and 11 confirm this in `events.csv`.

Your document says 7, tail and 5. The data contradict all three, so I followed the evidence under your note and recorded it in `conversation.md`.

**What I did not change**
- The arrival model (Poisson per period) and the service model (lognormal) are unchanged. The Part 2 tests were run with the logic mismatched, so they can't tell us anything about the input models. They need a new validation round.
- Server 1's behaviour had no mismatches. I only clarified when its rule is checked.

**Still open**
- The three logic changes above contradict your document. Please confirm them when you're available.
- Simultaneous-event ordering and within-period constant arrival rate are still unconfirmed from round 1.

The round-2 description is in `spec/round2.md`. The decisions and evidence are in `log.md`.

DESCRIPTION READY: round 2