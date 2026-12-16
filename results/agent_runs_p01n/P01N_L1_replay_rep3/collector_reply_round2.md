Round 2 is ready. The validation report had one clear logic error, and I fixed it. Input models are unchanged for now, because the report's Part 2 failures are mostly explained by that logic error.

**What the report showed.** Part 1 found 892 mismatches, all in Server 2's start rule. The real system started Server 2 with 3 waiting (739 cases) and 4 waiting (153 cases). The model started none of them. The real system never started Server 2 with 0 to 2 waiting, across 5,354 decisions. My description said "at least 5", which came from your document. The report's evidence is exact, so under your standing note I changed the threshold to **3**.

I checked the cited example in `events.csv` (day 1, period 3, t = 3.419). Customer 4 joins a queue that already holds customers 2 and 3, so 3 are waiting, and Server 2 starts customer 2. The rule therefore counts the customer who has just joined. The description now says so explicitly.

**What I did not change**
- **Input models.** Part 2 failed in every configuration (W 0.16 to 0.27, against roughly 0.05 allowed). Logic accounts for most of it (importance 0.93 for y1 and 0.88 for y2), and the collector rules say to fix logic first. I'll re-read Part 2 when the next report arrives.
- **Other rules.** Part 1 reported zero mismatches for admission, Server 1, queue discipline, timing and state bookkeeping, and no simulator errors.

**Files**
- Builder's `CLAUDE.md`: only the Server 2 rule line changed (checked against the round-1 backup and against `spec/round2.md`).
- `spec/round2.md`: the description, changes and open questions.
- `log.md` (rows 11–13) and `conversation.md`: the decision is recorded as taken under your note. If you disagree with the 3-waiting threshold, tell me and I'll revert it with the evidence noted.

DESCRIPTION READY: round 2