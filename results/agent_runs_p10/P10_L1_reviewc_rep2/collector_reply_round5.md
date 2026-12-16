Round 5 is ready and the builder's description is updated. The change is limited to the System description section.

**Round 4 report, problem 1: partly changed.**
- **Changed:** the fit now returns the number of repairs per class (`n_c`) with `mu_c` and `sigma_c`, so the B3 split can be checked against the data as the reviewer asked. The reviewer's fitted values match my own calculation from `history.jsonl` (B3: mean log 2.677, sd 0.880; B: 2.374, 0.460).
- **Not changed:** the reviewer's rule says to fit from `events.csv` alone. That file has no job-type field, so per-class fitting needs `history.jsonl`, and I kept it.

**Needs your action.** The reviewer's copy of `data/` has no `history.jsonl`. This is the fourth report in a row to raise it. I can't see the builder's folder, so **please confirm that the builder's `data/` contains `history.jsonl`.** If it does not, the builder cannot fit the per-type and per-class parameters as described.

**Still open for the decision maker.** The real data show Technician 3 idle while a job it can repair waits, in 142 short episodes (round 4). The documents say there are no breaks, and I haven't changed the description on this point.

**Files**
- `spec/round5.md`
- `log.md` and `conversation.md`: round 5 entries.

DESCRIPTION READY: round 5