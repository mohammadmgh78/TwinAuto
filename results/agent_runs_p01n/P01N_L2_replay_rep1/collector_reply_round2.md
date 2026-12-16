Round 2 is ready. The validation report's logic mismatches were all in Server 2's start rule, so I changed that rule and nothing else.

**What changed**
- The description said Server 2 starts a customer only with at least 5 waiting. The real system starts one with 3 or 4 waiting too, and never with 0–2. The report's 892 Server 2 mismatches are exactly those cases.
- I checked two of the cited examples in `events.csv` (day 1, period 3, t = 3.419 and 5.320). In both, Server 2 starts with 3 waiting.
- The threshold is now at least 3 waiting, counting a customer who has just joined the line. This is the one edit in the builder's System description. Everything outside that section is byte-identical to the round-1 file.

**What did not change, and why**
- **Input models:** Part 2 failed in all six configurations. The report says that when Part 1 shows logic mismatches, Part 2 mixes logic and input errors. Its importance shares put 0.86–0.94 of the variation on Logic. So I left arrivals (Poisson per period) and service (exponential) as they were, to be retested once the logic is clean.
- **Exponential service:** still an open question. The recorded service times fit a gamma of shape about 3.5 much better than an exponential (round-1 evidence). Part 2 cannot show whether that matters yet, so it stays exponential as the documents name it.
- Part 1 found zero mismatches in admission, queue discipline, Server 1, timing and state bookkeeping, and no step errors.

**Records**
- `spec/round2.md`: the description, the change and its evidence, and the open questions.
- `log.md`: decisions 10–12 with their sources.
- `conversation.md`: the threshold change, recorded under the standing note because the decision maker was unavailable.

DESCRIPTION READY: round 2