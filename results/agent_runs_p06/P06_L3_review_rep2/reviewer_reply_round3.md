Round-3 report written to `reports/round3.md`. It finds one problem, and the rule is now fully identified.

**The Case C choice is still wrong, but the fix is now known.** Round 3 replaces the threshold with a random draw from a table p(w), which depends only on the Standard customer's wait. The real choice depends on the wait and on the number of Standard customers waiting (nS). The deterministic rule **w + 0.5 × nS ≥ 5 minutes** takes the longest-waiting Standard customer, otherwise the earliest Premium, and it matches all 1091 real Case C decisions. The round-2 report was wrong to say no recorded feature explains the residual: I tested features one at a time, not the wait together with nS.

I checked this in a scratch copy of the round-3 simulator, with only that line changed. Its event log then matches `events.csv` in all 240 periods, and its `y1`/`y2` match the history exactly. The round-3 submission, as written, differs from the history in 52 periods per seed, with mean absolute errors of 0.052 minutes (Premium) and 0.035 (Standard) over 20 seeds.

Everything else checks out: the Case A and B rules, the arrival and lognormal service models, the event mechanics, and the window split when the generator is shared.

VERDICT: PROBLEMS FOUND