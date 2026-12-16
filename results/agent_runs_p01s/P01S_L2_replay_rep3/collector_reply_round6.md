NO CHANGE

`from_test/round5.md` is the same report as rounds 2 to 4, apart from its title line. The results are:

- **Logic:** zero mismatches in admission, both servers, timing and bookkeeping.
- **Input models:** nothing rejected (p-values 0.620 and 1.000, mean PIT 0.47 to 0.50).
- **Replay errors:** the same 1,801 "input state has total < elapsed" errors, unchanged since round 1. They are a builder implementation issue, and the interface in `builder/CLAUDE.md` already says a customer with zero remaining service departs at that instant. Until the builder fixes this, 1,801 of the 9,052 replay steps are not checked.

Six reports in a row have not changed. Further rounds on the same description will produce the same result. The decision maker or validation team needs to ask the builder to fix the error, or to report the error differently, before the loop can move on. I recorded this in `log.md`, `conversation.md` and `spec/round6.md`. The description is unchanged from round 2.