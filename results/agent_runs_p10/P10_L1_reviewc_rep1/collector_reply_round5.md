Round 5 is prepared. The System description changed in one place, and the rest of the builder's file is unchanged (verified by diff).

**What the round 4 report raised**

1. **Technician 3 share too high (28.2% in the model vs 25.0% in the data).** The report expected the repair times to be the cause, with the real repairs shorter than the model's. The data do not support that:
   - The repair-time fit from our `events.csv` (A 2.011, B 2.468, C 1.637 mean log repair time) matches the reviewer's own `params.json` to three decimals.
   - I also checked sampling error. Starts cluster by day, so the binomial ±1.2 points understates it. The day-clustered 95% range for the real share is 23.2% to 26.7%, and the model's 28.2% is still outside it. The gap is real, but the cause is not in the repair-time inputs.
   - I did not change the dispatch rule or the repair-time fit.

2. **`fit.py` opens `history.jsonl` unconditionally.** The description now says `history.jsonl` is opened only when `events.csv` has no `type` column. In our layout there is no `type` column, so the type must come from `history.jsonl`. The reviewer's layout has a `type` column, so there the file is not needed. The code is the builder's to fix.

**A finding for the decision maker (not changed)**

The real arrivals are not one third each. Type A is 38.7%, type B is 40.0%, and type C is 21.4% (1254 arrivals). The documents say A, B and C are equally likely, and type C is about 10 standard errors below one third. This may be part of the Technician 3 gap, since type C is the type that the specialists can share. I did not test that, because I cannot run the model. I kept the stated one-third probabilities: the decision maker stated them, and no report raises them. If the decision maker wants the data's mix, Input model 2 must change, and that needs their decision.

**Files**

- `spec/round5.md`: description copy, changes and open questions.
- `log.md` and `conversation.md`: round 5 entries.
- `tmp/r5_check.py`: the day-clustered sampling check.

DESCRIPTION READY: round 5