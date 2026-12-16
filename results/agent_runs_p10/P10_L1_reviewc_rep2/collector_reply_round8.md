Round 8 is ready and the builder's System description is updated. The diff is confined to the System description section, and the "Changes from the previous version" subsection lists each change.

**What the round 7 report raised, and what I changed**

1. **`events.csv` format (problem 1).** The reviewer's file is `day,time,event,id,server,type`, with day-relative time and no `period` column. Ours is `day,period,time,event,id,server`, with period-relative time and no type column. The description now accepts both. Period is the integer part of the day-relative time divided by 30. Job type comes from the `type` column if present, otherwise from `history.jsonl`.

2. **`history.jsonl` dependence and censoring (problem 2).** The 19 repairs still in progress at day end are now handled by a censored maximum-likelihood fit. Completed repairs use depart minus start from `events.csv`, and in-progress repairs are right-censored at 480 minus their start. I chose this over the reviewer's "exclude them" option, because it uses all of `events.csv` and does not read the in-progress service values. The difference from the previous estimator is at most 0.006 in μ and 0.007 in σ, so the fitted values barely move.

3. **Behaviour identical to rounds 4–6 (problem 3).** This is not a defect. The fit changed, not the simulated logic.

**Escalation (please check)**
- Please confirm which `events.csv` format the builder and the reviewer have, and whether it matches the documents. The two copies are different, and the reviewer's copy is the one that carries job types. If that copy is the real one, our copy is missing the type column.
- Please confirm that the builder's `data/` has the files the fit needs.

**Still open for the decision maker:** Technician 3 is idle with a waiting job in 142 short real-data episodes. The documents say there are no breaks, so I haven't changed the description on this point.

**Files**
- `spec/round8.md`
- `log.md` and `conversation.md`: round 8 entries, including the per-class censored-fit table.

DESCRIPTION READY: round 8