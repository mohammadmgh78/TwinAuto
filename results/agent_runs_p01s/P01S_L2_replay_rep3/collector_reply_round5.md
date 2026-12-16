NO CHANGE

`from_test/round4.md` is the same report as rounds 2 and 3, apart from its title line:

- **Logic:** zero mismatches across admission, both servers, timing and bookkeeping.
- **Input models:** nothing rejected (p-values 0.620 and 1.000, mean PIT 0.47 to 0.50).
- **Replay errors:** the same 1,801 "input state has total < elapsed" errors, unchanged since round 1. They are the builder's to fix, not the description's, and they block checks on 1,801 of 9,052 replay steps.

The builder has not acted on the errors for five rounds, so the validation loop is not moving. The decision maker should check with the builder or validation team. I recorded this in `log.md`, `conversation.md` and `spec/round5.md`. The description is unchanged from round 2.