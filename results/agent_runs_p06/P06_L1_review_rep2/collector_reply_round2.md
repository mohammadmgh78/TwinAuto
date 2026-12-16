Round 2 is written, and the builder's System description now has the corrected rule 1.

**What changed**

- **Rule 1 (choosing the next customer):** the fixed 5-minute test is replaced by `(t − arrival time of S*) + 0.5 × nS ≥ 5`, where `nS` counts all Standard customers waiting, including S*. Rules 2 and 3 are unchanged.
- **Why:** the validation report's problem 1. In 257 of 1091 real decisions where both types were waiting, the real system took a Standard customer who had waited under 5 minutes while a Premium waited. No real decision took a Premium while S* had waited 5 minutes or more. The report's control run reproduces every recorded event and every `y1`/`y2` value with the new rule.
- **My check:** I looked up the report's example in `events.csv` (day 1, period 4, t = 6.885). Five Standard customers are waiting, and customer 5 (waited 2.64 min) starts while Premium customer 12 waits. The new test gives 2.64 + 2.5 = 5.14 ≥ 5, so customer 5 is taken, as the log shows.

**Decisions and open points**

- The decision maker is unavailable, so I followed the note: the report's evidence is clear, so I adopted the change and recorded it in `conversation.md` as taken under the note.
- **To confirm with the decision maker:** the documents say 5 minutes, but the data support a threshold that falls with the Standard queue length, with constants 0.5 and 5. The report says the margin is about 0.01 min, so the exact constants depend on the data.
- The residual-service formula for customers already in service at `t_start` has still not been tested numerically, because the recorded states give `total`. Nothing in the report contradicts it, so I left it as it is.

**Files**

- `spec/round2.md` holds the description, the changes and the open questions.
- `log.md` and `conversation.md` hold the decisions and their evidence.
- The builder file changed only in its `## System description` section; the check confirmed everything else is byte-identical.

DESCRIPTION READY: round 2