Round 6 is prepared. The report's problems 2 and 3 are not caused by the description, and problem 1 depends on a file mismatch that only you can settle.

**Problem 1 (`fit.py` cannot run on the reviewer's `data/`): blocked.** The reviewer's `events.csv` has the header `day,time,event,id,server,cls` and no `period` column, and the reviewer has no `history.jsonl`. My `data/events.csv` has the header `day,period,time,event,id,server`, with `time` between 0 and 30 within each period and no `cls` column. These are two different files. The description now states the layout and time convention of the copy in `data/`, so the builder fits that file. Someone needs to confirm which copy the review uses. I can't make one description fit both.

**Problem 2 (round 5 model identical to round 4): expected.** The arrival counts from `events.csv` match `history.jsonl` in all 240 day-period cells, so the rates, `k`, `j` and `p` do not change. Nothing in the description needed to change for this.

**Problem 3 (consultation fit unchecked): no change.** The pooled check on all paired consultations in `data/` came out the same as in rounds 4 and 5. There are 946 consultations, with a mean of 10.17 minutes, 5.9% over 20 minutes, log-mean 2.188 and log-sd 0.510. The model gives about 10.2, 5.7%, 2.19 and 0.51. The fit stands.

**What changed in the builder's file:** only a statement of the `events.csv` layout and its time convention in the fitting paragraph, plus one matching line under Changes. A diff against the saved copy confirms the change, and the headings are unchanged.

Open items for you:
- Which copy of `data/` the reviewer uses. This has been raised in every round since round 1, and I can't resolve it from the collector side.
- Whether to keep the demand and period factors, which the decision maker has not confirmed.

Spec copy is in `spec/round6.md`. The log and conversation are updated.

DESCRIPTION READY: round 6