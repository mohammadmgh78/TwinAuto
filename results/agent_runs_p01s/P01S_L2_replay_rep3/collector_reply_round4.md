NO CHANGE

`from_test/round3.md` is identical to the round 2 report apart from its title line, so the builder's results have not changed since round 2:

- **Logic:** zero mismatches in admission, both servers, timing and bookkeeping.
- **Input models:** nothing rejected (p-values 0.620 and 1.000, mean PIT 0.47 to 0.50).
- **Replay errors:** the same 1,801 "input state has total < elapsed" errors as in every round. The description is not the cause. The builder must handle a remaining service time of zero (within rounding) as a departure at that instant, which the interface already specifies. Until it does, 1,801 of the 9,052 replay steps are not checked.

I recorded the no-change decision in `log.md`, `conversation.md` and `spec/round4.md`. The description is unchanged from round 2.