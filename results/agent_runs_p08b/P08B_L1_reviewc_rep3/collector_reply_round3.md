Round 3 is ready. The one substantive change is that arrival rates now vary by half-hour period. I did not adopt the report's Premium override, because the data contradict it.

**What I wrote**

- **Arrivals:** each class now has its own rate in each of the 16 periods, `lambda_{c,p}`. The rate is estimated as calls ÷ (15 days × 30 min). The per-period totals from `history.jsonl` match the report's table (187 to 188, total 5,129). The class totals (1,978 Premium, 3,151 Standard) match round 1.
- **Dispatch rule 1:** unchanged at 2.1 minutes, with no Premium override.

**Why no Premium override**

- The report's Problem 3 proposes that a Premium caller who has waited about 8 minutes is taken first. Tested on the 1,367 starts where both classes were waiting, an override at 8 minutes gives 347 disagreements. Without it there are 309.
- The report's example at 156.07 is misread. The event log shows Standard caller 106 (waited 2.51 min) starting at 156.059, on agent 2 when it freed up. Premium caller 103 (waited 8.33 min) starts only at 156.068, on agent 1. So the case supports the 2.1-minute rule, not the override.

**Not description changes**

- Round 2 Problem 2 (balks too rare) should follow from the arrival change. I will check it when the round 3 report arrives. If Standard balks are still too rare, the service fit is the next suspect.
- Round 2 Problem 4 (`params.json` not reproducible) is builder code.

**Files and process**

- The builder's `CLAUDE.md`: only the `## System description` section changed, and its headings are intact. The "Changes from the previous version" subsection lists only the arrival change.
- `spec/round3.md`, `log.md` and `conversation.md` are updated.
- I used two analysis scripts plus two targeted event queries, within the limit.
- While writing `spec/round3.md`, a bash-quoted Python edit mangled some lines. I rewrote them from a quoted script, then checked the final file with grep.

DESCRIPTION READY: round 3