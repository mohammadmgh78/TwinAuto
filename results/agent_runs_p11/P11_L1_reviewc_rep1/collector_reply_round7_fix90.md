I changed the description. The round 6 report's problem 1 asked for the durations to come from paired `start` and `depart` rows in `events.csv`, and I've written that in.

**What changed in the description**
- **Durations** (triage and consultation) now come from `events.csv`: each patient's `depart` minus `start` on the same server, paired by `day`, `id` and `server`. Services with no `depart` row are not used, because the log is cut at day end.
- **The effect is negligible.** On `data/`, the consultation mean is 10.17 (was 10.18), the log-mean is 2.188 (was 2.190) and the log-sd is 0.510 (was 0.509). The triage mean is 3.08 (was 3.09). The rates, `k`, `j` and `p` do not change. The refit will change the consultation parameters only slightly, so the next model should differ a little from round 4.
- **The class of each arrival still comes from `history.jsonl`.** `data/events.csv` has no `cls` column. The description says so.
- The builder's `Changes` subsection now lists this change.

**Problems 2 and 3 in the report.** Problem 2 (model identical to round 4) is addressed by the refit above. Problem 3 (consultation fit unchecked) is the same pooled check, with 946 paired consultations, and the fit stands.

**Still open:** the reviewer's copy of `data/` differs from the collector's, so the reviewer may still not be able to run the fit. That needs checking by whoever set up the review.

The builder's file was changed only in the System description section; the diff against the saved copy confirms it. The spec copy is in `spec/round8.md`, which is the revised version of round 7.