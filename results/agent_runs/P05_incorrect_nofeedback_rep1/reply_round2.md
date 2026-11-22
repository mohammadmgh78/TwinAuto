I've revised the model. The main change is the Standard-vs-Premium dispatch rule, which fits the data much better than before. Standard waits are still somewhat too narrow when the recorded arrivals and call durations are fixed, and further changes I tried didn't help.

**What I changed**
- **Dispatch rule.** The single biggest problem in round 1 was the cutoff. Fitted separately for each half-hour period, the best cutoff rose with congestion: about 4–6 min in quiet periods, 10–20 at the peaks. That ruled out a fixed threshold, including one that differs by day. Even day-specific cutoffs tuned on the same data didn't beat the random cutoff, and their intervals covered only 55%.
- **New rule.** An agent takes the longest-waiting Standard caller if that caller has waited at least c + k × (wait of the longest-waiting Premium caller). Otherwise it takes the longest-waiting Premium, and otherwise the longest-waiting Standard. The fitted values are c ≈ 4 and k = 0.3, essentially tied with c = 3 and k = 0.4, which keeps the manager's 3 minutes as the base. Setting k = 0 gives back the manager's rule.
- **Score.** The average CRPS of the predicted y (lower is better) fell from 1.60 to 1.12. A cutoff that grows with queue length instead scored worse (≥1.51).
- **Abandonment.** Refitted under the new rule: Standard 0.04/min, Premium about 0.001/min. That matches every lost customer I could reconstruct being Standard. Losses and end-of-period queues match the data reasonably well (Premium end-queues within a few customers).
- **Leftover threshold spread.** A small leftover spread in c (uniform on [0, 9]) is kept; its gain is marginal.
- **Premium always served.** The real data never has a half-hour with no Premium caller served. The old model produced such periods about 4% of the time; the new one doesn't.
- **Unchanged:**
  - Agent 2's lunch in periods 5–6.
  - Call length depending on the wait: log-means 1.04 / 1.48, σ = 0.51, threshold about 3.25 min.
  - Poisson arrival rates per class and period.

**Checks**
- With abandonment off and the cutoff at 3, the simulator still reproduces the exact replay (52 periods).
- How often 90% prediction intervals contain the real value, starting from each recorded state:

| | Inputs simulated | Recorded arrivals and calls |
|---|---|---|
| Premium wait (y1) | 91% | 86% |
| Standard wait (y2) | 83% | 74% |

- Newest-first service of Standard callers and mixed (fast/slow) Standard patience didn't improve the fit, so I left them out.
- `fit()` also works on a folder with only days 1–8 and recovers similar values: same lunch, abandonment, and k.

**Still open**
- **Standard waits too narrow** with recorded inputs (74% coverage).
- **Unexplained skips.** A few quiet periods show a waiting Standard caller being skipped for several minutes. No queue rule I tried reproduces this.
- **Rule form is uncertain.** The exact replays can't tell the new rule apart from the manager's. The choice rests on how well the predictions score.

Files read since my previous message: `sim/fit.py` (lines 185–259).

FINAL