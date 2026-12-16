Stage 1 now passes. Files read since my last message: `log.md`, `check/report.md`, `check/mismatches.csv`, `data/events.csv` (first lines), `data/history.jsonl` (through my lookup script), and `surrogates/surrogate.json` (its top-level keys only). I also read `surrogates/surrogate.py`, `report.md`, `description.md` and `sim/simulator.py` earlier.

## Summary

Stage 1 passes. The last `check_logic.py` run (2nd run of this round) gives:

| Component | Checked | Mismatches |
|---|---|---|
| C1 start or wait | 4858 | 0 |
| C2 which caller | 4858 | 12 |
| C3 which server | 4858 | 0 |
| timing | 9972 | 0 |
| state bookkeeping | 9972 | 0 |

C2 is at 99.75% against the 95% threshold, and there are no errors.

**What was wrong.** The class choice in dispatch came from the description's 5-minute rule, which the recorded agents did not follow in the 2–5 minute band. The validation team provides a surrogate for `c2` in `surrogates/`, which CLAUDE.md says replaces that decision.

**What I changed**
- `sim/surrogates/`: copied `surrogate.py`, `surrogate.json` and `__init__.py` unchanged.
- `sim/simulator.py`:
  - imports the surrogate from `sim/`, and removes the unused `_STANDARD_PATIENCE` constant.
  - keeps a `sg.Day` record, updated at each start, call end, arrival and balk (balks recorded as arrive then abandon).
  - in dispatch, the class comes from `sg.which_class`. Within that class, the caller who has waited longest is taken (earliest arrival, ties by lower id).
- `description.md`: only the dispatch rules are rewritten to say what the code now does. The input models, other sections and "Changes from the previous version" are untouched.
- `log.md`: appended a Round 2 section with the above and the counts.

**Choices I made**
- I applied only the `c2` surrogate. The surrogate file also contains a `c1` model, but the report names only `c2`, so start-or-wait stays on the description's rule (it already matches 100%).
- Within the class, the description's earliest-arrival rule is kept.

**Remaining 12 mismatches.** Each one is a class disagreement by the surrogate, where the model's class differs from the recorded class. In the same-class cases the model takes the longest-waiting caller, as the description says. So I found no logic fault behind them. They are surrogate error (its accuracy on held-out days is 98.8%), and I may not edit the surrogate.