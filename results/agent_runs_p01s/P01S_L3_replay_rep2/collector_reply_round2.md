Round 2 is prepared and in the builder's System description. The validation report's Part 1 (step replay) showed three logic errors in my round 1 description, and the cited events in `events.csv` confirm them. The decision maker is unavailable, so I followed the evidence under their standing note and recorded it in `conversation.md`.

**Changes to the logic**

1. **Capacity is 8, not 7.** Every arrival that found 7 in the system was admitted (162 of 162), and every arrival that found 8 balked (114 of 114). The 114 balks match the `n_balk` total in the history.
2. **Server 2 starts at 3 waiting, not 5.** It started every time it was idle with 3 or 4 waiting, and never with 0 to 2 waiting. The check still runs at the same two moments.
3. **Server 2 takes the customer who has waited longest**, not the most recently joined. The cited examples show this: at 5.385 on day 1, period 4, it started customer 3 rather than 7; at 4.323 on day 1, period 11, it started customer 0 rather than 5.

Server 1's rule, the timing rules and the state bookkeeping had zero mismatches, so they are unchanged. I kept the input models unchanged too. Part 2 cannot be read while the logic is wrong, so I did not interpret its results.

**Files**

- `spec/round2.md`: the System description, the changes from round 1, and the open questions.
- `builder/CLAUDE.md`: only the System description section changed. I checked the text before and after the heading, and the text after the Data heading, against a backup.
- `log.md` and `conversation.md`: the evidence and the decisions.

**Still open**

- The report has 179 queue-discipline mismatches, and I only checked four of them against the events. The next report will show whether "longest waiting" accounts for all of them.
- The same-instant ordering is still my own choice, and the report does not test it separately.

DESCRIPTION READY: round 2