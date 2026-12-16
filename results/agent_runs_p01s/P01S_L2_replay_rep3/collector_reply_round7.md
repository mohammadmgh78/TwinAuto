NO CHANGE

`from_test/round6.md` is the same report as rounds 2 to 5, apart from its title line:

- **Logic:** zero mismatches in admission, both servers, timing and bookkeeping.
- **Input models:** nothing rejected (p-values 0.620 and 1.000, mean PIT 0.47 to 0.50).
- **Replay errors:** the same 1,801 "input state has total < elapsed" errors. They are unchanged since round 1, and they leave 1,801 of 9,052 replay steps unchecked.

Seven reports have now produced the same result. The description has no logic or input-model finding to act on. The remaining problem is the builder's handling of zero remaining service at a departure, which `builder/CLAUDE.md` already specifies. I can add an explicit sentence to the description stating that a remaining time of zero or less (within rounding) departs at that instant. That is a clarification, not a logic change, but it departs from the NO CHANGE rule, so I have not made it. Tell me if you want it, or if the decision maker or validation team should take the error up with the builder.

I recorded this in `log.md`, `conversation.md` and `spec/round7.md`.