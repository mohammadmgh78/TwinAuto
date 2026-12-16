Round 3 is prepared. Problem 2 from the report is still open. It depends on which copy of `data/` the reviewer uses, which I cannot settle from here.

**Problem 1 (surge days): changed.** The data contradicts a constant daily arrival rate. Daily totals have variance/mean 2.7 (dispersion test p = 0.0005), and days 10 and 11 had 99 and 87 arrivals against a mean of 65. Following the decision maker's note, I added a day-level demand factor to the arrival model. Each day has a gamma-distributed multiplier with mean 1, applied to all 16 period rates. The shape is fitted by maximum likelihood to the daily totals; it comes out at about 47, a mild effect (coefficient of variation about 0.15). Each call redraws the factor from its conditional distribution given the arrivals already recorded that day. I chose this over the reviewer's option of calling day 10 a one-off, because the evidence is clear and the note says to follow it. The reviewer's "congested tail" gap (real periods with 6+ waiting at 10.8%, model at 1.3%) will probably not close fully with a factor this mild, so expect the next report to raise it again.

**Problem 2 (fit cannot be reproduced): not changed, and blocked.** The reviewer says `data/` has no `history.jsonl` and has an `outputs.csv`. My `data/` has `history.jsonl` and no `outputs.csv`. The reviewer also suggests fitting `p_urgent` from a `cls` column in `events.csv`, but my `events.csv` has no such column. So the two copies of `data/` differ, and no description change fixes that. Someone who set up the review needs to check which copy the reviewer reads.

**Other checks**
- The `consult.sigma` change in `params.json` (0.5094241958444689 to 0.509424195844469) is a float-representation difference with the same value.
- The round-1 patient-loss problem is confirmed fixed by the reviewer.
- The builder's file: only the System description section changed. A diff against the saved copy confirms it, and the headings are unchanged.
- Recorded in `log.md` and `conversation.md`, and the spec copy is in `spec/round3.md`.

**For the decision maker when available:** whether to keep the demand factor, change it, or treat day 10 as a one-off. The round-1 open questions (same-instant event order, triage variation, remaining-service rule) are still open, as the report did not raise them.

DESCRIPTION READY: round 3