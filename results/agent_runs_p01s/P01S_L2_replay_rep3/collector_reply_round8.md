NO CHANGE

`from_test/round7.md` is the same report as round 6, apart from its title line:

- **Logic:** zero mismatches in admission, both servers, timing and bookkeeping.
- **Input models:** nothing rejected (p-values 0.620 and 1.000, mean PIT 0.47 to 0.50).
- **Replay errors:** the same 1,801 "input state has total < elapsed" errors, unchanged since round 1.

Eight rounds have now produced the same results. The only open issue is the builder's handling of zero remaining service at a departure, which `builder/CLAUDE.md` already specifies. I have not changed the description, because the rule for no change applies. The offer from last round stands: I can add an explicit clarification that a remaining time of zero or less departs at that instant. Otherwise, the decision maker or validation team needs to ask the builder to fix the error.

I recorded this in `log.md`, `conversation.md` and `spec/round8.md`.