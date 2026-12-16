Round 4 is prepared, but I did not change the description. The report's problems are not fixed by a description change this round, and one of them is blocked on your data.

**Blocked: problem 2 (the fit cannot be checked against `data/`).** This is the third report to raise it. The reviewer's `data/` has no `history.jsonl` and has an `outputs.csv`. My `data/` has `history.jsonl` and no `outputs.csv`. The reviewer's suggested fix, fitting from `events.csv`, cannot give `p_urgent` because `events.csv` has no class column. Someone who set up the review needs to check which copy of `data/` the reviewer uses. I left the description as it was.

**Problem 1 (congested tail still too rare): recorded, not fixed.** The report asked for a check of the service fit before any change. Pairing each patient's start and depart rows in `events.csv` gives the same durations as the `service` values in `history.jsonl`. The pooled consultation fit matches the data (share over 20 minutes 5.9% real vs 5.7% model, log-mean 2.188 vs 2.19, log-sd 0.510 vs 0.51). Triage also matches. So the report's day-7 lead was a one-day fluctuation, and the service fit is not the cause. Under the report's rule I recorded the gap as a limitation. The real congested periods also cluster in five days, so part of the gap may be sampling. Whether to accept the limitation, or to look for another cause such as arrival timing within the day, is a decision for the decision maker.

**What I changed**
- The description is unchanged from round 3.
- In the builder's file, the `### Changes from the previous version` subsection now says `None`, so the builder changes nothing on its next build. A diff shows only that subsection changed. The file's other content is untouched.
- Recorded in `spec/round4.md`, `log.md` and `conversation.md`.

I also noticed that `log.md`, `conversation.md` and the builder's file were modified on disk during this session, after my last reads. My own edits were checked against the saved copies, and nothing else in the builder's file differs from them.

DESCRIPTION READY: round 4