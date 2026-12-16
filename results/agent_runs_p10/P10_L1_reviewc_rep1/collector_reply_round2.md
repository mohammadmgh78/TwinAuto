Round 2 is prepared. The builder's System description has been updated, and only that section changed (verified by diff against a saved copy).

**What the round 1 report raised, and what I changed**

1. **Completed repairs were re-queued (problem 1).** The description already said a job "leaves the shop when its repair ends", but it did not say the job can't come back. I made that explicit: only jobs that have arrived and not yet started are in the queue, a finished job leaves the shop with a `depart` event, and each job is started at most once. This is a clarification of the round 1 rule, not a new rule.

2. **Fit not reproducible (problem 2).** I defined the two fits the report asked for:
   - Arrival rate per period: `lambda_p` = arrivals in period `p` over all days ÷ (number of days × 30 minutes).
   - Repair time: the `service` value of each start in `history.jsonl`. I checked that it equals depart minus start in `events.csv` for all 1226 matched jobs (max difference 1e-6 min), once both times are on the day clock. Then `mu_k` and `sigma_k` are the maximum-likelihood estimates from `ln(s)`. The MLE choice is my decision, not from the documents.

**Things for the decision maker to check**

- The report says `data/` holds only `events.csv` and `outputs.csv` with no `history.jsonl`. The `data/` in this collector folder has `events.csv` and `history.jsonl`, and no `outputs.csv`. The reviewer may have seen a different folder. This is not a description issue, but it should be checked.
- In `events.csv`, times are relative to the start of their period, so the period offset must be added to compare across periods. This is in the open questions.
- In the data, 1254 jobs arrived, 1245 started and 1226 departed. The description does not say how a repair running past the end of the day is recorded. The report did not raise this, so I left it unchanged and listed it as an open question.

**Files**

- `spec/round2.md`: the description copy, changes and open questions.
- `log.md` and `conversation.md`: round 2 entries. The conversation entry records the decision as taken under `decision_maker_note.md`.
- `tmp/`: three short check scripts and a copy of the builder file from before my edit.

I used three scripts, all checks on the data for the two problems the report raised. I did not analyse the data further.

DESCRIPTION READY: round 2