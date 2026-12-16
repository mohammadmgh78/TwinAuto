Round 7 is a no-change round. The builder's System description already matches the round 6 text, so I did not touch the builder's file.

**Round 6 report, problem 1 (`history.jsonl` missing from the reviewer's data): not a description change.** This is the sixth report with this problem. Its suggested rule is to fit from `events.csv` alone, which I can't adopt. That file has no job-type field, so the per-type and per-class parameters cannot be fitted from it. The description already names `history.jsonl` as the source and says why.

**Round 6 report, problem 2 (round 6 identical to rounds 4 and 5): not a defect.** The only change was a docstring line in `fit.py`.

**The block is in the data, not the description.** Repeating the same rule would not move anything. Please do the following:
1. Copy `history.jsonl` into the reviewer's `data/` folder. Without it, the reviewer cannot check the fitted parameters.
2. Confirm that the builder's `data/` contains `history.jsonl`. If it does not, the builder cannot fit the parameters.

**Still open for the decision maker**
- Technician 3 idle with a waiting job (142 short episodes in the real data). The documents say there are no breaks, so the description still follows them on this point.
- Whether type probabilities should vary over the day (not raised by any report).

**Files**
- `spec/round7.md`: the description copy, with "None in round 7".
- `log.md` and `conversation.md`: round 7 entries.

NO CHANGE